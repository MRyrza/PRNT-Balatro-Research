from huggingface_hub import snapshot_download
print("downloading Qwen2.5-1.5B-Instruct ...", flush=True)
p=snapshot_download(repo_id="Qwen/Qwen2.5-1.5B-Instruct", local_dir=r"E:\model\models\Qwen2.5-1.5B-Instruct", allow_patterns=["*.json","*.safetensors","*.model","tokenizer*","*.txt","merges.txt","vocab.json"])
print("DONE",p)
