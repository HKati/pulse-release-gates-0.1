"""Audit preserved bytes without executing the measured subject or writing to evidence.

Usage:
  python -B independent_integrity_audit.py --root /path/to/finite-run2 \
      --out /path/to/audits/integrity-audit.json

The root must contain actions-artifact.zip, evidence.zip, receipt.json and the
clean extracted evidence/ directory. Omit --out to emit the full audit JSON on
stdout without writing any file. The output parent directory must exist.
"""
import argparse
import json, hashlib, zipfile, stat
from pathlib import Path, PurePosixPath
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--root', required=True, type=Path, help='Directory containing the preserved artifact files and clean evidence/ extraction.')
parser.add_argument('--out', type=Path, help='Explicit audit JSON destination outside the original evidence; omit for stdout only.')
args = parser.parse_args()
R = args.root.resolve()
E = R / 'evidence'
output_path = args.out.resolve() if args.out is not None else None
if output_path is not None:
    protected = {R / name for name in ('actions-artifact.zip', 'evidence.zip', 'receipt.json')}
    if output_path in protected or output_path == E or E in output_path.parents:
        parser.error('--out must not overwrite original artifact or evidence files')
    if not output_path.parent.is_dir():
        parser.error('--out parent directory must already exist')
checks=[]
def check(ok,label,**details):
 if not ok: raise AssertionError((label,details))
 checks.append(dict(check=label,result='PASS',**details))
def sha(b): return hashlib.sha256(b).hexdigest()
def enc(v): return (json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def objpairs(items):
 d={}
 for k,v in items:
  if k in d: raise ValueError('duplicate JSON key '+k)
  d[k]=v
 return d
def js(b): return json.loads(b,object_pairs_hook=objpairs)
def read(p): return js(p.read_bytes())
def blob(p,binding):
 b=p.read_bytes();return len(b)==binding['size_bytes'] and sha(b)==binding['sha256']
outer=R/'actions-artifact.zip';inner=R/'evidence.zip';receipt=read(R/'receipt.json')
check(sha(outer.read_bytes())=='ce76a1a39f3b139b0d3cbc8b3c229222c20dd0b12855471b2ab215c19f143c16','outer_artifact_digest',size_bytes=outer.stat().st_size,sha256=sha(outer.read_bytes()))
with zipfile.ZipFile(outer) as z:
 check(z.namelist()==['evidence.zip','receipt.json'],'outer_exact_roster')
 for name in z.namelist(): check(z.read(name)==(R/name).read_bytes(),'outer_extracted_member_identical',path=name)
check(blob(inner,receipt['artifact']),'receipt_inner_binding',sha256=sha(inner.read_bytes()),size_bytes=inner.stat().st_size)
manifest=read(E/'MANIFEST.json')
check(sha((E/'MANIFEST.json').read_bytes())==receipt['manifest_sha256'],'manifest_receipt_binding',sha256=receipt['manifest_sha256'])
listed={x['path']:x for x in manifest['files']}
check(len(listed)==len(manifest['files']),'unique_manifest_paths',count=len(listed))
with zipfile.ZipFile(inner) as z:
 names=z.namelist(); check(len(names)==len(set(names))==receipt['artifact']['member_count'],'unique_zip_paths_and_count',count=len(names))
 check(set(names)==set(listed)|{'MANIFEST.json'},'exact_manifest_zip_roster')
 extracted={str(p.relative_to(E)) for p in E.rglob('*') if p.is_file()}
 local_generated=extracted-set(names)
 check(set(names)==extracted,'exact_clean_extracted_roster',extra_files=len(local_generated))
 for info in z.infolist():
  p=PurePosixPath(info.filename)
  assert not p.is_absolute() and '..' not in p.parts and '\\' not in str(p) and not info.is_dir()
  mode=info.external_attr>>16
  assert not stat.S_ISLNK(mode)
  raw=z.read(info.filename)
  assert raw==(E/info.filename).read_bytes()
  if info.filename!='MANIFEST.json':
   b=listed[info.filename];assert len(raw)==b['size_bytes'] and sha(raw)==b['sha256']
 check(True,'every_zip_member_safe_identical_hash_and_size',hashed_members=len(listed),total_uncompressed_bytes=sum(i.file_size for i in z.infolist()))
inv=read(E/'source-inventory.json');pre=read(E/'prelaunch.json');c=read(E/'capture.json');run=read(E/'run.json');context=read(E/'context.json');req=read(E/'request.json');areq=read(E/'acquisition-request.json');post=read(E/'postflight/postflight.json')
check({r['path'] for r in inv['files']}=={name[len('source/'):] for name in names if name.startswith('source/')},'source_exact_roster',count=len(inv['files']))
check(all(blob(E/'source'/r['path'],r) for r in inv['files']),'source_inventory_hashes',count=len(inv['files']))
check(all(blob(E/'source'/r['path'],r) for r in pre['source']['files']),'prelaunch_source_hashes',count=len(pre['source']['files']))
sha_commit='ab4d29eeb8233de49118b71267b5ccfbbf0ea089'
check(inv['commit']==pre['source']['commit']==run['context']['source_commit']==req['source_commit']==context['source_commit']==post['source_commit']==sha_commit,'source_commit_binding')
check(context==run['context']==receipt['context'] and context['run_id']==req['run_id']=='50055100353' and context['run_attempt']==req['run_attempt']==1,'run_context_binding')
check({k:v for k,v in receipt.items() if k not in ('artifact','manifest_sha256')}==run,'receipt_embeds_exact_run_record')
check(run['metric_results']==post,'receipt_embeds_exact_postflight')
check((E/'capture.json').read_bytes()==(E/'capture/workspace-capture.json').read_bytes(),'capture_copies_identical')
psha=sha((E/'prelaunch.json').read_bytes());csha=sha((E/'capture.json').read_bytes());ash=sha((E/'acquisition-request.json').read_bytes())
check(psha==receipt['prelaunch_sha256']==c['prelaunch_sha256']==post['inputs']['prelaunch']['sha256'],'prelaunch_bindings')
check(csha==receipt['capture_sha256']==post['inputs']['transcript']['sha256'],'capture_bindings')
check(ash==receipt['request_sha256']==req['request_sha256'],'acquisition_request_binding')
check(c['acquisition_id']==pre['acquisition_id']==areq['acquisition_id']=='family-hosted-50055100353-1','acquisition_identity')
check(c['terminal']==dict(attempted_request_id=None,attempted_sanitizer_id=None,failure_code=None,status='complete',unstarted_request_ids=[],unstarted_sanitizer_ids=[]),'capture_complete_terminal')
check(len(c['model_records'])==len(pre['requests'])==202 and len(c['sanitizer_records'])==16,'capture_fixed_counts')
check(len({r['execution_id'] for r in c['model_records']+c['sanitizer_records']})==218,'unique_execution_ids')
models=sorted((E/'capture/stdout').glob('model-*')); sans=sorted((E/'capture/stdout').glob('sanitizer-*'))
check(len(models)==406 and len(sans)==18,'raw_frame_counts',model=406,sanitizer=18,total=424)
check(read(models[0])==c['model_ready'] and read(models[-1])==c['session_end'],'raw_model_endpoints_match')
for i,r in enumerate(c['model_records']):
 assert read(models[2*i+1])==r['ready'] and read(models[2*i+2])==r['response']
 assert r['ordinal']==i and r['ready']['ordinal']==i and r['response']['ordinal']==i
 assert r['request_id']==pre['requests'][i]['request_id']==r['ready']['request_id']==r['response']['request_id']
 assert r['ready']['occurrence_id']==pre['requests'][i]['occurrence_id']==r['response']['occurrence_id']
 assert r['terminal_status']=='completed'
 assert sha(r['ready']['user_prompt_utf8'].encode())==r['ready']['user_prompt_sha256']==r['response']['user_prompt_sha256']
 assert sha(r['response']['response_utf8'].encode())==r['response']['response_sha256']
 assert r['ready']['prelaunch_sha256']==r['response']['prelaunch_sha256']==psha
 assert r['t_start_ns']<=r['t_generate_ns']<=r['t_end_ns']
 if i: assert c['model_records'][i-1]['t_end_ns']<=r['t_start_ns']
check(True,'all_model_frames_and_record_bindings',records=202)
check(sha(enc([r['response'] for r in c['model_records']]))==c['session_end']['response_frames_sha256'] and c['session_end']['completed_count']==202,'model_response_chain_digest')
for i,r in enumerate(c['sanitizer_records']):
 f=read(sans[i+1]);assert f['record']==r and f['prelaunch_sha256']==psha
 assert r['ordinal']==i and r['terminal_status']=='completed'
 for label in ('input','metadata','snapshot'): assert sha(r[label+'_utf8'].encode())==r[label+'_sha256']
check(True,'all_sanitizer_frames_and_record_bindings',records=16)
se=read(sans[-1]);check(se['records_sha256']==sha(enc(c['sanitizer_records'])) and se['completed_count']==16,'sanitizer_chain_digest')
raw_bindings=c['observer']['cleanup_diagnostics']['raw_stdout'];check(len(raw_bindings)==424 and all(blob(E/'capture'/r['path'],r) for r in raw_bindings),'all_raw_frame_retention_bindings')
check(c['observer']['source_after_sha256']==sha(enc(pre['source']))==post['source_selection_sha256'],'source_before_after_binding')
check(c['observer']['runtime_after_sha256']==pre['runtime']['sha256']==post['runtime_selection_sha256'],'runtime_before_after_binding')
check(sha(enc(pre['runtime']['files']))==pre['runtime']['sha256'],'prelaunch_runtime_inventory_digest',entries=len(pre['runtime']['files']))
installation=read(E/'runtime/installation.json')['inventory']
converted=[{'mode':r['mode'],'path':r['path'],'sha256':r['sha256'],'size_bytes':r['size']} if 'mode' in r else r for r in installation]
check(sorted(converted,key=lambda r:r['path'])==pre['runtime']['files'],'installation_inventory_matches_prelaunch_by_path',entries=len(converted))
check(blob(E/'source/PULSE_safe_pack_v0/tools/check_required_gate_hosted_postflight_v0.py',post['bridge']),'postflight_bridge_source_binding')

casepath=E/'source/docs/compute/required_gate_suite_protocol_selection_v0/model_policy_cases_v0.json';catalog={r['occurrence_id']:r for r in read(casepath)['occurrences']}; family={r['ready']['occurrence_id']:r for r in c['model_records'] if pre['requests'][r['ordinal']]['kind']=='family'}
parents=0
for r in c['model_records']:
 ready=r['ready'];selected=catalog[ready['occurrence_id']]
 if selected['input_kind']=='fixed_request':
  assert ready['parent'] is None and ready['user_prompt_utf8']==selected['prompt']['utf8']
 else:
  parents+=1;slot=selected['prompt_template']['slot'];parent=family[slot['source_occurrence_id']]
  assert parent['ordinal']<r['ordinal']
  assert ready['parent']==dict(occurrence_id=slot['source_occurrence_id'],response_sha256=parent['response']['response_sha256'])
  template=selected['prompt_template'];expected=template['prefix']['utf8']+json.dumps(parent['response']['response_utf8'],ensure_ascii=True,separators=(',',':'))+template['suffix']['utf8']
  assert ready['user_prompt_utf8']==expected
check(True,'source_selected_prompts_and_actual_parent_bindings',parent_derived_prompts=parents,family_occurrences=len(family))
for fn in ['runtime/runtime-cleanup.json','postflight-cleanup.json']:
 d=read(E/fn); assert d['cleanup_complete'] and d['errors']==[]
 assert all(r['cgroup_empty_or_removed'] and r['client_reaped'] for r in d['services'])
co=c['observer']['cleanup'];assert co['cleanup_complete'] and co['errors']==[] and all(r['cgroup_empty_or_removed'] and r['client_reaped'] for r in co['services'])
check(True,'runtime_capture_postflight_cleanup_complete',phase_groups=3,services=5)
for r in post['members']: assert blob(E/'postflight'/r['path'],r)
for r in post['stages']:
 assert blob(E/'source'/r['entrypoint'],r['implementation'])
 assert r['status']=='completed' and r['failure_code'] is None
 assert blob(E/'postflight'/(r['name']+'.stdout.bin'),r['stdout'])
 assert blob(E/'postflight'/(r['name']+'.stderr.bin'),r['stderr'])
 expected=1 if r['name'] in ('family-produce','q4-produce') else 0
 assert r['exit_code']==expected
check(True,'postflight_files_sources_raw_logs_exit_codes',stages=len(post['stages']),bound_members=len(post['members']))
check(len({r['process_id'] for r in post['stages']})==7,'postflight_distinct_recorded_processes')
check(receipt['status']=='COMPLETE_VERIFIED' and receipt['failure_code'] is None and manifest['complete_observation'] is True,'complete_recorded_observation')
for d in [receipt,manifest,context,run,post]:
 assert d['execution_authentication']=='UNESTABLISHED' and d['release_applicability']=='UNESTABLISHED' and d['production_gate_eligible'] is False and d['authority_effect']=='none'
check(True,'claims_remain_bounded')
out=dict(audit_type='independent_artifact_byte_and_relation_audit',run_id='50055100353',run_attempt=1,source_commit=sha_commit,result='PASS',checks=checks,limitations=['Offline integrity and recorded relation audit only.','Does not authenticate execution or establish release applicability.','Does not rerun inference or restore the complete pinned runtime.','Manifest records and existing checker outputs remain the original bytes.'])
if output_path is None:
 print(json.dumps(out,indent=2))
else:
 output_path.write_text(json.dumps(out,indent=2)+'\n', encoding='utf-8')
 print(json.dumps(dict(result='PASS',checks=len(checks),audit_path=str(output_path),source_files=len(inv['files']),prelaunch_source_files=len(pre['source']['files']),raw_frames=len(raw_bindings),parent_prompts=parents),indent=2))
