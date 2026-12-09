import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readdirSync,readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {DatabaseSync} from 'node:sqlite';
import {fileURLToPath} from 'node:url';

const root=new URL('../',import.meta.url);
const require=createRequire(import.meta.url);
const {build}=createRequire(require.resolve('wrangler/package.json'))('esbuild');
const bundled=await build({entryPoints:[fileURLToPath(new URL('src/index.ts',root))],
  bundle:true,format:'esm',platform:'node',write:false});
const {default:worker}=await import('data:text/javascript;base64,'+Buffer.from(bundled.outputFiles[0].contents).toString('base64'));
const sha=value=>createHash('sha256').update(value).digest('hex');

function sqlite() {
 const db=new DatabaseSync(':memory:');
 const migrations=new URL('migrations/v1/',root);
 for(const name of readdirSync(migrations).filter(x=>x.endsWith('.sql')).sort())
  db.exec(readFileSync(new URL(name,migrations),'utf8'));
 function statement(sql,args=[]){
  const stmt=db.prepare(sql);
  return {bind:(...values)=>statement(sql,values),
   first:async()=>stmt.get(...args)||null,all:async()=>({results:stmt.all(...args)}),
   run:async()=>({success:true,results:stmt.all(...args)}), execute:()=>({results:stmt.all(...args)})};
 }
 return {db,prepare:statement,async batch(statements){
  db.exec('BEGIN');
  try{const results=statements.map(value=>value.execute());db.exec('COMMIT');return results;}
  catch(error){db.exec('ROLLBACK');throw error;}
 }};
}

test('Casino authenticates with a browser-bound single-use transaction and isolated session',async t=>{
 const DB=sqlite();
 t.after(()=>DB.db.close());
 const origin='https://dev-gambling-community.119shenhao.workers.dev';
 const center='https://dev-identity-center.119shenhao.workers.dev';
 const client='gambling-community-dev';
 const env={DB,APP_ENV:'preview',CASINO_EMBED_AUTH_ENABLED:'true',IDENTITY_LOGIN_ENABLED:'true',
  IDENTITY_ISSUER:center,IDENTITY_REDIRECT_URI:origin+'/api/auth/identity/callback',
  IDENTITY_CLIENT_ID:client,IDENTITY_CLIENT_SECRET:'test_'.padEnd(48,'x')};
 const centerUser=crypto.randomUUID(),forumUser=crypto.randomUUID(),webToken='browser-existing-session-token';
 DB.db.prepare('INSERT INTO users(id,nickname) VALUES(?,?)').run(forumUser,'Existing member');
 DB.db.prepare("INSERT INTO auth_identities(id,user_id,provider,provider_subject) VALUES(?,?,'identity_center',?)")
  .run(crypto.randomUUID(),forumUser,centerUser);
 DB.db.prepare('INSERT INTO user_sessions(id,user_id,token_hash,expires_at) VALUES(?,?,?,?)')
  .run(crypto.randomUUID(),forumUser,sha(webToken),Math.floor(Date.now()/1000)+300);
 const send=(path,body,cookie='',embed=true,requestOrigin=origin)=>{
  const headers={cookie,origin:requestOrigin};
  if(embed)headers['x-gambling-embed']='casino-v1';
  if(body)headers['content-type']='application/json';
  return worker.fetch(new Request(origin+path,{method:body?'POST':'GET',headers,body:body&&JSON.stringify(body)}),env);
 };
 const prepare='/api/auth/sso/prepare',consume='/api/auth/sso/consume';
 assert.equal((await send(prepare,{},'',true,'https://appassets.androidplatform.net')).status,403);
 assert.equal((await send(prepare,{},'',false)).status,503);
 const probe=await send(prepare,{});
 assert.equal((await probe.json()).browser_ready,false);
 const context=probe.headers.get('set-cookie').split(';')[0];
 assert.match(probe.headers.get('set-cookie'),/Secure; HttpOnly; SameSite=None/);
 const transaction=await (await send(prepare,{},context)).json(),ticket='t'.repeat(54);
 const submission={ticket,transaction_id:transaction.transaction_id};
 assert.equal((await send(consume,submission)).status,401);
 let redeemCount=0;
 t.mock.method(globalThis,'fetch',async(url,options)=>{
  assert.equal(url,center+'/v1/sso/tickets/redeem');
  assert.match(options.headers.authorization,/^Basic /);
  assert.deepEqual(JSON.parse(options.body),{ticket,transaction_binding:transaction.transaction_binding});
  ++redeemCount;
  return Response.json({user_id:centerUser,client_id:client});
 });
 const response=await send(consume,submission,context);
 assert.equal(response.status,200);
 assert.match(response.headers.get('set-cookie'),/^__Host-gc_embed=.*; Secure; HttpOnly; SameSite=None$/);
 const embedded=response.headers.get('set-cookie').split(';')[0];
 assert.equal((await send(consume,submission,context)).status,401);
 assert.equal(redeemCount,1);
 const me=async(cookies,mode=true)=>(await (await send('/api/me',null,cookies,mode)).json()).user;
 assert.equal((await me(embedded)).id,forumUser);
 assert.equal(await me(embedded,false),null);
 assert.equal(await me('gc_session='+webToken),null);
 assert.equal((await me('gc_session='+webToken,false)).id,forumUser);
 assert.equal((await send('/api/auth/logout',{},embedded+'; '+context)).status,200);
 assert.equal(await me(embedded),null);
 assert.equal((await me('gc_session='+webToken,false)).id,forumUser);
 assert.equal((await (await send(prepare,{},context)).json()).browser_ready,false);
});
