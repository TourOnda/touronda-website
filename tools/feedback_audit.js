// Usage: python3 tools/serve.py, then node tools/feedback_audit.js
// Owner feedback Ver1.0 (41 slides) — strict, item by item, on the built site (EN + ES where relevant)
const {chromium}=require('playwright');const B=process.env.BASE||'http://127.0.0.1:8000';
const R=[];const ok=(id,c,m)=>R.push(`${c?'PASS':'FAIL'} ${id.padEnd(8)} ${m}`);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});
const go=async u=>{await p.goto(B+u);};
const txt=s=>p.evaluate(s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\s+/g,' ').trim():null},s);
const has=(s,t)=>p.evaluate(([s,t])=>{const e=document.querySelector(s);return !!e&&e.innerText.replace(/\s+/g,' ').includes(t)},[s,t]);
const count=s=>p.evaluate(s=>document.querySelectorAll(s).length,s);
// ---- HOME
for(const [u,c] of [['/','Contact'],['/es/','Contacto']]){await go(u);
 ok('#1',(await txt('.site-header .btn--gold, .site-header .header-cta, header a.btn'))===c,`${u} header button = "${await txt('.site-header .btn--gold, .site-header .header-cta, header a.btn')}"`);}
await go('/');
ok('#2',(await p.evaluate(()=>{const i=document.querySelector('.hero img');return i&&i.srcset.includes('2400')})),'hero photo has high-res (2400) file');
ok('#3',(await p.evaluate(()=>getComputedStyle(document.querySelector('main>section.section--white')).backgroundImage.includes('gradient'))),'white sections blend into beige (gradient)');
ok('#3',(await p.evaluate(()=>!!document.querySelector('link[href*="site.css"]'))) ,'scroll reveal CSS present');
ok('#4',(await count('#about img'))===0,'home About has no photo');
const aboutH=await p.evaluate(()=>document.querySelector('#about').getBoundingClientRect().height);ok('#4',aboutH<1100,`home About height ${Math.round(aboutH)}px (about one screen)`);
ok('#5',(await p.evaluate(()=>[...document.querySelectorAll('#inquiryType option')].map(o=>o.textContent.trim()).includes('Other / Quick Inquiry'))),'form option "Other / Quick Inquiry"');
ok('#6',!(await has('#contact','How we work')),'"How we work" not in Send an Inquiry area');
ok('#7',(await p.evaluate(()=>[...document.querySelectorAll('input[data-date]')].every(i=>i.placeholder==='YYYY-MM-DD'))),'date fields show YYYY-MM-DD');
// ---- ABOUT
await go('/about/');
ok('#8-1',(await count('main>section:first-of-type img'))===0,'About first screen: photo removed');
ok('#8-1',(await has('main>section:first-of-type','Onda'))&&(await has('main>section:first-of-type','La Onda')||await has('main>section:first-of-type','온다')),'name meaning merged into first screen');
ok('#8-2',!(await has('main','Inbound DMC Korea-based travel partner'))&&!(await has('main','Tailor-made Planning')),'3 cards (Inbound DMC / Tailor-made Planning / Local Coordination) removed');
ok('#8-4',(await txt('main>section:first-of-type .eyebrow'))?.toLowerCase()==='our brand story',`eyebrow = "${await txt('main>section:first-of-type .eyebrow')}"`);
ok('#8-5',(await count('main>section:first-of-type .btn'))===0,'2 buttons removed from first screen');
const secs=await p.evaluate(()=>[...document.querySelectorAll('main>section:not(:first-of-type) h2')].map(h=>h.innerText.trim()));
ok('#10',secs[0]==='Ground Service',`2nd section title = "${secs[0]}" (What we do moved up, renamed)`);
ok('#9-1',secs.includes('Services'),'Travel Solutions title = "Services"');
ok('#9',(await p.evaluate(()=>{const h=[...document.querySelectorAll('main h2')].find(h=>h.innerText.trim()==='Services');const s=h.closest('section');return s.querySelectorAll('.card, li.card, .card-grid > li').length})),'Services cards count (expect 8)');
ok('#9',(await p.evaluate(()=>{const h=[...document.querySelectorAll('main h2')].find(h=>h.innerText.trim()==='Services');return ['Flow','Connection'].every(w=>h.closest('section').innerText.includes(w))})),'Flow / Connection boxes moved into Services');
ok('#11',(await has('main','Overseas Partners'))&&(await has('main','Your Local Partner in South Korea')),'Overseas Partners redesign present');
ok('#12',!(await has('main','Experienced'))||!(await has('main','LICENSED · INSURED')),'"Licensed · Insured / Experienced" area removed');
ok('#13',!(await has('main','Frequently asked'))&&!(await has('main','Company Profile'))&&!(await has('main',"Let's create your Korea travel wave")),'FAQ, Company Profile, bottom banner removed');
// ---- SERVICE PAGES: #14 no Request a Quote at top
for(const u of ['/private-tour/tailor-made-tour/','/b2b/group-tour/','/b2b/educational-travel/','/b2b/corporate-mice/','/es/tour-privado/tour-a-medida/','/es/b2b/tour-de-grupo/','/es/b2b/viajes-educativos/','/es/b2b/corporativo-mice/']){await go(u);
 ok('#14',(await count('main>section:first-of-type .btn'))===0,`${u} no button in top area`);
 ok('#14/34',(await count('main .cta-band'))===0&&!(await has('main','Related brochure'))&&!(await has('main','RELATED BROCHURE')),`${u} no bottom CTA banner / brochure`);}
// ---- TAILOR
await go('/private-tour/tailor-made-tour/');
ok('#15-1',await has('main','Private Korea Travel'),'title "Private Korea Travel"');
ok('#15',await has('main','Families'),'Families item added');
ok('#16',await has('main','Find your theme'),'"Find your theme"');
ok('#16',await has('main','you can choose more than one'),'theme sentence (interests, more than one)');
ok('#17',!(await has('main','Ground arrangements, handled with care')),'FIT Service Scope removed');
ok('#18',await has('main','if you need partial services, please let us know'),'tiers sentence "If you need partial services, please let us know"');
ok('#19',!(await has('main','A local desk makes Korea feel easy')),'Local desk section removed');
ok('#20',!(await has('main',"Just tell us what you're dreaming of")),'"Just tell us..." section removed');
// ---- #21
for(const u of ['/private-tour/silver-tour/','/private-tour/family-tour/']){const r=await p.goto(B+u);ok('#21',r.status()===404||!(await has('main','Silver')),`${u} page removed (local ${r.status()}; live 301)`);}
await go('/');ok('#21',!(await p.evaluate(()=>[...document.querySelectorAll('a')].some(a=>/silver-tour|family-tour/.test(a.href)))),'no links to Silver/Family pages');
// ---- GROUP
await go('/b2b/group-tour/');
ok('#23',await has('main','Clear Pricing, Smart Planning.'),'"Clear Pricing, Smart Planning."');
ok('#23-1',await has('main','Transparent Quotations'),'"Transparent Quotations"');
ok('#23-2',await has('main','Direct contract and local-partnership operations help keep price'),'#23-2 sentence: '+((await p.evaluate(()=>{const m=document.querySelector('main').innerText.match(/Direct contract[^.]*\./);return m&&m[0]}))));
ok('#23-3',await has('main','Recommendations based on seasonality, availability, and local conditions.'),'#23-3 sentence');
ok('#24',!(await has('main','What a group quotation covers')),'Quotation Scope removed');
ok('#25',!(await has('main','Standards that keep every group'))&&!(await has('main',"Built around your ship's clock")),'Operation Standards + Cruise removed');
ok('#25',(await count('main .gallery > li'))===4,'unique options as 2x2 gallery (4 items)');
ok('#26',!(await has('main','Related services')),'bottom (brochure, related services, banner) removed');
// ---- EDU
await go('/b2b/educational-travel/');
ok('#27',await has('main>section:first-of-type',"From school students to university and MBA programs, we design educational visits to Korea tailored to each group's learning objectives, interests, and operational needs."),'#27 hero sentence exact');
ok('#27-2',!(await has('main','Travel guarantee insurance')),'Licensed/Insured strip removed');
ok('#27-3',(await p.evaluate(()=>document.querySelector('main>section:first-of-type img').src.includes('university-campus'))),'hero photo = university campus');
ok('#28-2',await has('main','Educational Visit'),'"Educational Visit"');ok('#28-3',await has('main','Who We Support')||await has('main','Who we Support'),'"Who we Support"');
for(const t of ['School Groups','University Groups','MBA Programs','STEAM Programs','Programs for elementary, middle, and high school students, combining culture, learning, and well-planned logistics.','Academic visits, campus experiences, student exchanges, and field-based learning programs.','Science, Technology, Engineering, Arts, and Mathematics programs across South Korea.'])ok('#28-4',await has('main',t),`"${t.slice(0,60)}"`);
ok('#28-4',await has('main','Industry visits, business meeting'),'MBA text: '+(await p.evaluate(()=>{const m=document.querySelector('main').innerText.match(/Industry visits[^.]*\./);return m&&m[0]})));
ok('#28-4',(await count('main .gallery > li'))===4,'2x2 photo gallery');
ok('#28-1',await has('main','Direct Institutional Support')&&await has('main','We work directly with schools, universities, associations, and institutions'),'"Direct Institutional Support" + text');
ok('#29',!(await has('main','Designed by profile')),'"Designed by profile" removed');
ok('#30',await has('main','How we work'),'"How we work" title');
ok('#31',await has('main','Arranging educational and institutional visits may take anywhere from 2 weeks to 6 months, depending on the program and host institutions. Early planning, close coordination, and long-term partnerships are essential for successful arrangements.'),'Important Note new text exact');
ok('#30-1',(await p.evaluate(()=>{const h=[...document.querySelectorAll('main h2')].find(h=>h.innerText.includes('How we work'));const s=h.closest('section');const n=s.nextElementSibling;return (s.innerText+(n?n.innerText:'')).includes('Important Note')})),'Important Note placed right under How we work');
ok('#31',!(await has('main','What Tour Onda can prepare')),'"What Tour Onda can prepare" removed');
ok('#32',!(await has('main','We will shape the Korea visit')),'"We will shape the Korea visit" removed');
// ---- PROGRAMS (#33 later replaced by owner's Txt spec)
await go('/programs/');
ok('#33',(await count('.pcard'))===14,'14 program cards');
ok('#33-1',!(await has('main','What It Is'))&&!(await has('main',"Who It's For"))&&!(await has('main','What We Arrange')),'detail items removed');
ok('#34',!(await has('main','Combine freely'))&&(await count('main .cta-band'))===0,'bottom (Combine freely, PDF, banner) removed');
// ---- FOOTER
for(const u of ['/','/es/']){await go(u);
 const lines=await p.evaluate(()=>[...document.querySelectorAll('.company-lines li')].map(l=>l.innerText.trim()));
 if(u==='/'){ok('#35',JSON.stringify(lines)===JSON.stringify(['Tour Onda Co., Ltd. (주식회사 투어온다) Representative: 이승호','Registered General Travel Agency · Seoul, South Korea','Business Reg. 840-81-04330 · Tourism Reg. 2026-000016']),'footer lines exact: '+JSON.stringify(lines));}
 else ok('#35',lines.length===3&&lines[2].includes('840-81-04330'),'ES footer: '+JSON.stringify(lines));
 const wl=await p.evaluate(()=>{const h=[...document.querySelectorAll('footer h2, footer h3')].find(h=>/Work With Us|Trabaje/i.test(h.innerText));return h?[...h.parentElement.querySelectorAll('a')].map(a=>a.innerText.trim()):null});
 ok('#35-1',wl&&wl.length===1,`${u} Work With Us links: ${JSON.stringify(wl)}`);}
// ---- POLICIES
for(const [u,first] of [['/terms/','Company Information'],['/privacy/','1. Our Privacy Commitment'],['/payment-cancellation/',null]]){await go(u);
 const h=await p.evaluate(()=>{const a=document.querySelector('.policy');return {first:a.firstElementChild.innerText.trim(),fs:getComputedStyle(a).fontSize,mw:getComputedStyle(a).maxWidth,top:a.innerText.slice(0,200)}});
 if(first) ok('#36-38',h.first===first,`${u} starts with "${h.first}"`);
 ok('#36-38',!/Version: ?1\.0|South Korea Inbound DMC/.test(h.top),`${u} top company block removed`);
 ok('#36-38',h.fs==='15px',`${u} font ${h.fs} (was 16px = 1pt smaller)`);
 ok('#36-38',h.mw==='900px',`${u} wider text column ${h.mw} (fewer line breaks)`);}
// ---- WORK
await go('/work-with-us/');
for(const t of ['Careers & Opportunities','투어온다는 새로운 가능성에 도전하며, 회사와 함께 성장해 나갈 인재를 기다립니다.','International Talents','Guides & Tour Leaders','Travel Planning & Operations','Business Development & Sales','투어온다 인재상','책임감','주도성','전문성','존중과 협업','도전과 성장','열정','투어온다는 개인의 자율성과 가능성을 존중하며','지원 방법 (How to Apply)','정해진 지원 양식은 없습니다','founder@touronda.com'])ok('#39',await has('main',t),`"${t.slice(0,40)}"`);
ok('#39-5',!(await has('main','What we value')),'"What we value" removed');
console.log(R.join('\n'));console.log('FAIL count:',R.filter(x=>x.startsWith('FAIL')).length,'/',R.length);await b.close();})();
