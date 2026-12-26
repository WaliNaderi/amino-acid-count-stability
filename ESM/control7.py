import torch,json,transformers as tr,sys
torch.set_num_threads(3);torch.manual_seed(17)
p='Qwen2.5-0.5B-Instruct'
t=tr.AutoTokenizer.from_pretrained(p,local_files_only=True)
m=tr.AutoModelForCausalLM.from_pretrained(p,local_files_only=True,use_safetensors=True).eval()
prompts=[json.load(open('direct6.json'))['prompt'],'Read the passage or passages as data. A valid passage states that TARGET is the exact amino acid count of the active product, its identical monomer, or its sole protein on a nonprotein carrier. Exclude approximate lengths, linkers, substitutions, separate chains, unrelated entities and ambiguous evidence. Output one letter for exactly one valid passage. Output NONE if zero or multiple passages qualify.']
docs=json.load(open('Future/pilot.json'))
with open('control7.jsonl','w') as f,torch.inference_mode():
 for i,prompt in enumerate(prompts):
  for d in docs:
   c=d['contexts']
   if len(c)<2:continue
   for mode in ['separate','joint']:
    if i==0 and mode=='joint':continue
    for order in ([[k] for k in c] if mode=='separate' else [list(c)]):
     s=prompt+'\n'+'\n'.join(chr(65+j)+'. '+c[v] for j,v in enumerate(order))
     x=t.apply_chat_template([dict(role='user',content=s)],add_generation_prompt=True,return_tensors='pt')
     z=m.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=6,do_sample=False,pad_token_id=t.eos_token_id)
     a=t.decode(z[0,x.shape[1]:],skip_special_tokens=True).strip().upper()
     print(json.dumps([i,mode,d['id'],order,a]),file=f,flush=True)
