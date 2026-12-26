import torch,json,transformers as tr,hashlib
from pathlib import Path
torch.set_num_threads(4);torch.manual_seed(17)
p='Qwen2.5-1.5B-Instruct'
info=json.load(open(p+'.json'))
expected=next(x['lfs']['sha256'] for x in info['siblings'] if x['rfilename']=='model.safetensors')
assert hashlib.file_digest(open(p+'/model.safetensors','rb'),'sha256').hexdigest()==expected
t=tr.AutoTokenizer.from_pretrained(p,local_files_only=True,padding_side='left')
m=tr.AutoModelForCausalLM.from_pretrained(p,torch_dtype=torch.bfloat16,local_files_only=True,use_safetensors=True).eval()
prompt=json.load(open('Future/qwen.json'))['prompt']
rows=[(d['id'],k,t.apply_chat_template([dict(role='user',content=prompt+v)],tokenize=False,add_generation_prompt=True)) for d in json.load(open('Future/pilot.json')) for k,v in d['contexts'].items()]
rows.sort(key=lambda r:len(r[2]))
assert len(rows)==151
with open('large7.jsonl','w') as f,torch.inference_mode():
 for i in range(0,len(rows),6):
  batch=rows[i:i+6]
  x=t([r[2] for r in batch],return_tensors='pt',padding=True,add_special_tokens=False)
  z=m.generate(**x,max_new_tokens=6,do_sample=False,pad_token_id=t.eos_token_id)
  for r,out in zip(batch,z):
   a=t.decode(out[x.input_ids.shape[1]:],skip_special_tokens=True).strip().upper()
   print(json.dumps([r[0],r[1],a]),file=f,flush=True)
