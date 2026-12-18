// node extraire.js page.html marquer_empl.json > contenus.json : textes actuels de la page, au format des tables Grist
const fs=require('fs');const [,,p,empl]=process.argv;const s=fs.readFileSync(p,'utf8');const E=JSON.parse(fs.readFileSync(empl,'utf8'));
const lit=k=>{let i=s.indexOf(k);if(i<0)throw k;i=s.indexOf(k)+k.length-1;const o=s[i],c=o==='{'?'}':']';let d=0,q=null;for(let j=i;j<s.length;j++){const ch=s[j];if(q){if(ch==='\\'){j++;continue}if(ch===q)q=null;continue}if(ch==='"'||ch==="'"||ch==='`'){q=ch;continue}if(ch===o)d++;else if(ch===c){d--;if(!d)return Function('return '+s.slice(i,j+1))()}}throw 'fin '+k};
const EN=lit('const EN={');
const TXT=lit('const TXT={');
const i=s.indexOf('const INS=[');const INS=lit('const INS=[');
const dec=t=>t.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&nbsp;/g,'\u00a0');
const T=[];let o=1;
for(const [cle,lab] of Object.entries(E)){const m=s.match(new RegExp('<(\\w+)[^>]*\\sdata-c="'+cle.replace(/\./g,'\\.')+'"[^>]*>([^<]*)</\\1>'));if(!m){console.error('absent',cle);continue}
 const fr=dec(m[2]).trim();T.push({Ordre:o++,Cle:cle,Emplacement:lab,Texte:fr,Anglais:EN[fr]||"",Conseil:fr.length?`≈ ${Math.max(10,Math.round(fr.length/10)*10)} caractères`:"peut rester vide"})}
const mi=s.indexOf('const mots=');const mm=s.slice(mi,s.indexOf('\n',mi)).match(/:\[em\.textContent,([^\]]*)\]/);const mots=mm?Function('return ['+mm[1]+']')():[];
T.splice(2,0,{Ordre:0,Cle:"accueil.mots",Emplacement:"Accueil · autres mots en couleur qui défilent (séparés par | )",Texte:mots.join(" | "),Anglais:"",Conseil:"4 ou 5 fins de phrase courtes"});
T.forEach((t,k)=>t.Ordre=k+1);
const C=Object.entries(TXT).map(([n,p])=>({Commune:n,Phrase:p,Anglais:EN[p]||""}));
const I=INS.map((x,k)=>({Ordre:k+1,Afficher:true,Illustration:x.ill,Lieu:x.lieu,Titre:x.titre,Question:x.q,Reponse:x.rep,Texte:x.txt,Latitude:x.lat,Longitude:x.lon,Source:x.src||"",Titre_anglais:EN[x.titre]||"",Lieu_anglais:EN[x.lieu]||"",Question_anglais:EN[x.q]||"",Reponse_anglais:EN[x.rep]||"",Texte_anglais:EN[x.txt]||""}));
const ill=[...s.slice(s.indexOf('const ILL={'),i).matchAll(/^ (\w+):`<svg/gm)].map(m=>m[1]);
const mail=(s.match(/:"([^"]+)"\)\(CT\(\)\.destinataire\)/)||[])[1]||"";
console.log(JSON.stringify({Textes:T,Communes:C,Insolite:I,Rencontres:[],Contacts:mail?[{Ordre:1,Afficher:false,Fonction:"Destinataire des messages du site (prototype)",Structure:"",Telephone:"",Courriel:mail,Site_web:"",Recoit_les_messages:true}]:[],_illustrations:ill},null,1));
