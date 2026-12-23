"""Readers: something that takes a page image and a question and returns text.

  patram       BharatGen Patram 1.5 7B on a local GPU (the model this project is built for)
  qwen3vl-4b   Qwen3-VL-4B-Instruct, an open model of the same kind, used as the comparison reader

Every answer is appended to recordings/<reader>.jsonl. With a recording the evaluation runs again on any
computer without a GPU, and a judge can compare our recorded text with a fresh run.
"""
import hashlib
import io
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = {"patram": "bharatgenai/Patram1.5-7B", "qwen3vl-4b": "Qwen/Qwen3-VL-4B-Instruct"}


class NotRecorded(LookupError):
    pass


def key(reader, image, prompt):
    h = hashlib.sha256()
    h.update(reader.encode())
    h.update(f"{image.size}{image.mode}".encode())
    h.update(image.tobytes())
    h.update(prompt.encode())
    return h.hexdigest()[:24]


class Recorder:
    """Answers from the recording; asks `live` (if there is one) for anything new and records it."""

    def __init__(self, name, live=None, folder=None):
        self.name, self.live = name, live
        self.path = Path(folder or ROOT / "recordings") / f"{name}.jsonl"
        self.seen, self.by_tag = {}, {}
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                row = json.loads(line)
                self.seen[row["key"]] = row
                self.by_tag[row["tag"], row["prompt"]] = row

    def ask(self, image, prompt, tag=""):
        k, asked = key(self.name, image, prompt), hashlib.sha256(prompt.encode()).hexdigest()[:12]
        if k not in self.seen and self.live is None and tag.startswith("data/") and (tag, asked) in self.by_tag:
            return self.by_tag[tag, asked]  # same file and question; another Pillow version resized it a bit differently
        if k not in self.seen:
            if self.live is None:
                raise NotRecorded(f"{self.name} has no recorded answer for {tag or 'this page'}")
            started = time.perf_counter()
            text, tokens = self.live.generate(image, prompt)
            self._keep(k, tag, asked, text, tokens, time.perf_counter() - started)
        return self.seen[k]

    def _keep(self, k, tag, asked, text, tokens, seconds, **more):
        row = {"key": k, "tag": tag, "prompt": asked, "text": text, "tokens": tokens, "seconds": round(seconds, 3), **more}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.seen[k] = row

    def ask_ahead(self, questions, batch):
        """Answers many (image, prompt, tag) at once, `batch` at a time. `seconds` is then a share of the batch."""
        waiting = []
        for image, prompt, tag in questions:
            k = key(self.name, image, prompt)
            if k not in self.seen:
                waiting.append((k, image, prompt, tag))
            if len(waiting) == batch:
                self._run(waiting)
                waiting = []
        if waiting:
            self._run(waiting)

    def _run(self, waiting):
        started = time.perf_counter()
        answers = self.live.generate_many([w[1] for w in waiting], [w[2] for w in waiting])
        share = (time.perf_counter() - started) / len(waiting)
        for (k, _, prompt, tag), (text, tokens) in zip(waiting, answers):
            self._keep(k, tag, hashlib.sha256(prompt.encode()).hexdigest()[:12], text, tokens, share, batch=len(waiting))


class LocalModel:
    """A vision-language model through Transformers, greedy decoding.

    quant: "4bit" (fits a 10 GB budget) or "none" (BF16; Patram needs a 20 GB+ GPU for that).
    """

    def __init__(self, name, quant="4bit", max_new_tokens=900, vram_gb=None):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig
        repo = os.environ.get("DOBARA_MODEL_PATH") or MODELS[name]
        custom = name == "patram"  # Patram ships its own model code; Qwen does not need any
        token = os.environ.get("HF_TOKEN")
        if vram_gb:
            total = torch.cuda.get_device_properties(0).total_memory / 2**30
            torch.cuda.set_per_process_memory_fraction(min(1.0, vram_gb / total))
        options = {"trust_remote_code": custom, "token": token}
        load = {"dtype": torch.bfloat16, "device_map": "cuda:0"}
        if quant == "4bit":
            # Patram's code casts pixels to the vision tower's weight dtype, so the tower (0.8 GB) stays in BF16.
            keep = ["vision_tower", "adapter", "lm_head"] if custom else None
            load["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                             bnb_4bit_compute_dtype=torch.bfloat16,
                                                             llm_int8_skip_modules=keep)
        self.torch = torch
        self.processor = AutoProcessor.from_pretrained(repo, **options)
        self.model = AutoModelForImageTextToText.from_pretrained(repo, **options, **load).eval()
        self.max_new_tokens = max_new_tokens

    def generate(self, image, prompt):
        return self.generate_many([image], [prompt])[0]

    def generate_many(self, images, prompts):
        chats = [[{"role": "user", "content": [{"type": "image", "image": i}, {"type": "text", "text": p}]}] for i, p in zip(images, prompts)]
        padding = {}
        if len(chats) > 1:
            self.processor.tokenizer.padding_side = "left"
            padding = {"padding": True}
        inputs = self.processor.apply_chat_template(chats if len(chats) > 1 else chats[0], tokenize=True, add_generation_prompt=True,
                                                    return_dict=True, return_tensors="pt", **padding)
        inputs = {k: v.to(self.model.device) if hasattr(v, "to") else v for k, v in inputs.items()}
        with self.torch.inference_mode():
            out = self.model.generate(**inputs, max_new_tokens=self.max_new_tokens, do_sample=False)
        new = out[:, inputs["input_ids"].shape[1]:]
        texts = self.processor.batch_decode(new, skip_special_tokens=True)
        ends = self.processor.tokenizer.all_special_ids
        return [(t.strip(), sum(int(x) not in ends for x in row)) for t, row in zip(texts, new)]


class VllmServer:
    """Patram behind the vLLM server from its model card (DOBARA_VLLM_URL, model name "patram")."""

    def __init__(self, url, model="patram", max_new_tokens=900):
        self.url, self.model, self.max_new_tokens = url.rstrip("/"), model, max_new_tokens

    def generate(self, image, prompt):
        import base64
        import urllib.request
        buffer = io.BytesIO()
        image.save(buffer, "PNG")
        data = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()
        body = {"model": self.model, "temperature": 0, "max_tokens": self.max_new_tokens,
                "messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": data}},
                                                          {"type": "text", "text": prompt}]}]}
        request = urllib.request.Request(self.url + "/v1/chat/completions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=300) as response:
            answer = json.load(response)
        return answer["choices"][0]["message"]["content"].strip(), answer.get("usage", {}).get("completion_tokens", 0)

    def generate_many(self, images, prompts):
        return [self.generate(i, p) for i, p in zip(images, prompts)]


def open_reader(name, live=False, quant="4bit", vram_gb=None):
    if name not in MODELS:
        raise ValueError(f"unknown reader {name}; choose from {', '.join(MODELS)}")
    if not live:
        return Recorder(name)
    url = os.environ.get("DOBARA_VLLM_URL")
    return Recorder(name, VllmServer(url) if url and name == "patram" else LocalModel(name, quant, vram_gb=vram_gb))
