"""Run the shipped UI JavaScript with deferred responses and inert DOM nodes."""
import json
import shutil
import subprocess
import unittest

from padmint.ui import PAGE, strings


@unittest.skipUnless(shutil.which('node'), 'Node is needed to exercise browser JavaScript')
class WindowScriptTests(unittest.TestCase):
    def run_case(self, case):
        page = PAGE.split('<script>')[1].split('</script>')[0]
        data = {'games': [], 'downloads': [], 'later': [], 'lang': 'en', 'text': strings('en')}
        script = r'''
const assert = require('node:assert/strict');
const element = () => ({value:'',textContent:'',children:[],dataset:{},style:{setProperty(){}},
  classList:{add(){},remove(){},toggle(){},contains(){return false}},
  setAttribute(){},scrollIntoView(){},focus(){},
  append(...args){this.textContent+=args.map(x=>typeof x==='string'?x:x.textContent).join('')},
  replaceChildren(...args){this.textContent='';this.append(...args)}});
const elements = new Map();
const document = {documentElement:{},querySelectorAll:()=>[],createElement:element,
  getElementById:id=>{if(!elements.has(id))elements.set(id,element());return elements.get(id)}};
function scrollTo(){}
''' + page.replace('__TOKEN__', 'fixture').replace('__DATA__', json.dumps(data)) + r'''
cards=()=>{};
D.games=['a','b'].map(id=>({id,name:id,needs_file:true,formats:[],files:[],ids:[],
  platforms:[{id:'ios',label:'iOS'},{id:'macos',label:'Mac'}]}));
const goodPlan={repo:'https://example.invalid',needs:[],tools:[],inputs:[]};
global.fetch=async()=>({json:async()=>goodPlan});
const pending=[];
post=(url,body)=>new Promise(resolve=>pending.push({url,body,resolve}));
function select(id){choose(id);dev='ios';ready()}
(async()=>{
''' + case + r'''
})().catch(error=>{console.error(error);process.exitCode=1});
'''
        result = subprocess.run(['node'], input=script, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_game_storage_counts_only_owned_files_and_opens_storage(self):
        self.run_case(r'''
const items=[
 {game:'a',kind:'game',size:4000000,removable:false},
 {game:'a',kind:'game',size:2000000,removable:true},
 {game:'a',kind:'apps',size:1000000,removable:true},
 {game:'a',kind:'cache',size:3000000,removable:true},
 {game:'b',kind:'game',size:9000000,removable:false},
 {kind:'tool',size:3000000000,removable:true}];
ST={state:'ready',when:Date.now()/1000,items};
choose('a');
assert.equal($('gameUsage').textContent,'10 MB in PadMint’s folder · 6 MB can go');
choose('b');
assert.equal($('gameUsage').textContent,'9 MB in PadMint’s folder');
assert.equal(gameUsage('c',items),'0 KB in PadMint’s folder');
let destination;
go=v=>{destination=v};
$('gameStorage').onclick();
assert.equal(destination,'storage');
assert.equal(pending.filter(r=>r.url.includes('remove')).length,0);
''')

    def test_game_storage_polls_once_then_shares_the_scan_across_games(self):
        self.run_case(r'''
const calls=[],timeouts=[];
global.setTimeout=fn=>timeouts.push(fn);
fetch=async url=>{
  if(!url.startsWith("/api/storage"))return {json:async()=>goodPlan};
  calls.push(url);
  return {json:async()=>calls.length===1?{state:'measuring'}:
    {state:'ready',when:Date.now()/1000,items:[{game:'a',size:2000000},{game:'b',size:5000000}]}};
};
choose('a');
await new Promise(resolve=>setImmediate(resolve));
assert.equal($('gameUsage').textContent,S.st_calc);
await timeouts.shift()();
assert.equal($('gameUsage').textContent,'2 MB in PadMint’s folder');
choose('b');
assert.equal($('gameUsage').textContent,'5 MB in PadMint’s folder');
assert.deepEqual(calls,['/api/storage?fresh=1','/api/storage']);
''')

    def test_late_storage_scan_does_not_relabel_another_game(self):
        self.run_case(r'''
let finish;
fetch=()=>new Promise(resolve=>{finish=resolve});
sel='a';
const old=loadStorage(true,sel);
sel='b';
$('gameUsage').textContent='second game';
finish({json:async()=>({state:'ready',items:[]})});
await old;
assert.equal($('gameUsage').textContent,'second game');
fetch=async()=>{throw Error('offline')};
await loadStorage(true,sel);
assert.equal($('gameUsage').textContent,'');
''')

    def test_last_seen_ipad_does_not_hide_a_build_or_offer_it_again(self):
        self.run_case(r'''
const kart=D.games[0];kart.id='kartpad';
V={done:true,games:{kartpad:'v0.8.16'}};
D.library=[{id:'kartpad',platform:'ios',version:'v0.8.16',when:1798329600}];
const ipad={id:'pad',kind:'ipad',name:'My iPad',reachable:false,checked:1795132800,
            apps:[{game:'kartpad',version:'0.8.11'}]};
I.devices=[ipad];
for(const state of ['idle','checking','ready']){
  I.state=state;
  copiesBox(kart);
  const text=$('copies').textContent;
  assert.match(text,/Built for iPhone\/iPadv0.8.16/);
  assert.ok(text.includes(ago(D.library[0].when)));
  assert.ok(text.includes('My iPadv0.8.11last seen '+ago(ipad.checked)));
  assert.doesNotMatch(text,/not installed|is out|To update/);
  assert.equal(inView('kartpad','updates'),false);
  assert.doesNotMatch(row(kart,0).textContent,/On iPad|0.8.11/);
  for(view of ['mine','dev:pad']){
    const line=mgRow('kartpad',0).textContent;
    assert.match(line,/last seen/);
    assert.match(line,/0.8.16/);
    assert.doesNotMatch(line,/Update to|Installed/);
  }
}
V.games.kartpad='v0.8.17';
assert.deepEqual(stateOf('kartpad').old.map(c=>c.version),['0.8.16']);
assert.match(row(kart,0).textContent,/v0.8.16 → v0.8.17/);
view='updates';
assert.match(mgRow('kartpad',0).textContent,/Update to v0.8.17/);
ipad.reachable=true;
assert.deepEqual(stateOf('kartpad').old.map(c=>c.version),['0.8.11']);
ipad.apps[0].version='0.8.17';
assert.equal(inView('kartpad','updates'),false);
assert.doesNotMatch(mgRow('kartpad',0).textContent,/last seen|0.8.16/);
''')

    def test_cached_only_and_mixed_devices(self):
        self.run_case(r'''
V={done:true,games:{a:'v2'}};
I={state:'ready',devices:[{id:'pad',kind:'ipad',name:'iPad',apps:[{game:'a',version:'1'}]}]};
assert.equal(inView('a','updates'),false);
assert.match(mgRow('a',0).textContent,/Not reachable/);
assert.doesNotMatch(mgRow('a',0).textContent,/Installed|Up to date/);
assert.doesNotMatch(row(D.games[0],0).textContent,/On iPad/);
I.devices.push({id:'phone',kind:'iphone',name:'Phone',reachable:true,apps:[{game:'b',version:'1'}]});
D.library=[{id:'a',platform:'ios',version:'v2'},{id:'b',platform:'ios',version:'v2'}];
assert.equal(inView('b','dev:pad'),false);
assert.doesNotMatch(mgRow('a',0).textContent,/not found|not installed/);
I.devices[1].apps.push({game:'a',version:'1.5'});
assert.deepEqual(stateOf('a').old.map(c=>c.version),['1.5']);
view='dev:pad';
assert.doesNotMatch(mgRow('a',0).textContent,/Update to|Up to date|Installed/);
''')

    def test_older_success_cannot_replace_a_newer_rejected_file(self):
        self.run_case(r'''
select('a');
const older=useFile('/old.exe'), newer=useFile('/patch.exe');
pending[1].resolve({problem:'Wrong input'});await newer;
pending[0].resolve({});await older;
assert.equal(file,null);assert.equal($('path').value,'/patch.exe');
assert.equal($('fileState').textContent,'Wrong input');
/* Nothing can be built, so the action now leads straight back to the file step. */
assert.equal($('make').disabled,false);assert.equal($('make').dataset.action,'file');
''')

    def test_switching_away_and_back_discards_old_validation(self):
        self.run_case(r'''
select('a');const old=useFile('/old.exe');
back();select('b');assert.equal(reading,false);
select('a');pending[0].resolve({});await old;
assert.equal(file,null);assert.equal($('fileState').textContent,'');
assert.equal($('make').disabled,false);assert.equal($('make').dataset.action,'file');
''')

    def test_stale_error_does_not_disable_a_new_valid_selection(self):
        self.run_case(r'''
select('a');const old=useFile('/old.exe'), current=useFile('/current.exe');
pending[1].resolve({});await current;
pending[0].resolve({problem:'Old failure'});await old;
assert.equal(file,'/current.exe');assert.equal($('make').disabled,false);
assert.match($('fileState').textContent,/current.exe/);
''')

    def test_cancelled_picker_does_not_orphan_validation_already_in_progress(self):
        self.run_case(r'''
select('a');const checking=useFile('/current.exe'), picking=$('choose').onclick();
pending[1].resolve({path:null,available:true});await picking;
pending[0].resolve({});await checking;
assert.equal(reading,false);assert.equal(file,'/current.exe');assert.equal($('make').disabled,false);
''')

    def test_unrestricted_input_guidance_does_not_show_a_restrictive_format_list(self):
        self.run_case(r'''
select('a');
const plan={repo:'https://example.invalid',needs:[],tools:[],inputs:[
  {formats:['exe'],description:'Original installer.'},{description:'Or another original file.'}]};
showPlan(plan);
assert.match($('fileHint').textContent,/Or another original file/);
assert.doesNotMatch($('fileHint').textContent,/File types:/);
plan.inputs.pop();showPlan(plan);
assert.match($('fileHint').textContent,/File types: EXE/);
''')

    def test_stale_prerequisites_cannot_block_new_input(self):
        self.run_case(r'''
select('a');const plans=[];
fetch=(url)=>new Promise(resolve=>plans.push({url,resolve}));
file='/old.exe';const old=pickDevice('ios');
file='/Halo.XISO';const current=pickDevice('ios');
assert.equal($('make').disabled,true);
assert.match(plans[1].url,/disc=%2FHalo.XISO/);
plans[1].resolve({json:async()=>goodPlan});await current;
plans[0].resolve({json:async()=>({...goodPlan,needs:[{label:'Wine',ok:false,note:'PC only'}]})});await old;
assert.equal(blocked,false);assert.equal($('make').disabled,false);
''')

    def test_failed_plan_keeps_build_disabled(self):
        self.run_case(r'''
select('a');file='/Halo.iso';fetch=async()=>{throw new Error('connection failed')};
await pickDevice('ios');assert.equal($('make').disabled,true);
assert.match($('plan').textContent,/connection failed/);
''')

    def test_file_picker_response_is_discarded_after_switching_games(self):
        self.run_case(r'''
select('a');const picking=$('choose').onclick();select('b');
pending[0].resolve({path:'/old.exe',available:true});await picking;
assert.equal(pending.length,1);assert.equal(file,null);assert.equal(reading,false);
''')

    def test_second_click_does_not_open_another_picker(self):
        self.run_case(r'''
select('a');const picking=$('choose').onclick();
assert.equal($('choose').disabled,true);await $('choose').onclick();
assert.equal(pending.filter(p=>p.url=='/api/pick').length,1);
pending[0].resolve({path:null,available:true});await picking;
assert.equal($('choose').disabled,false);
''')


if __name__ == '__main__':
    unittest.main()
