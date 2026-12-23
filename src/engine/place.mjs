import {host,lay} from "./shoot.mjs"; import vm from "vm";
const g=host(null); const R=vm.runInContext("({ROUTES,SIZE,project,LENS})",g); const items=[{url:"x/assets@n/"+process.argv[2],x:0,y:0,w:364,h:381.3,o:1,mode:"fill"}],key=process.argv[3];
const put=(n,x,y,z)=>{const[a,b,up]=R.SIZE[n],[u,v]=R.project(x,y,z+up),P=364,Q=P*R.LENS.ratio,w=a/101*P,h=b/101*P;items.push({url:`x/assets@n/life/${n}-${key}.png`,x:u*P-w/2,y:v*Q-h/2,w,h,o:1,mode:"fit"})};
for(const n in R.ROUTES){const[a,b,c,d]=R.ROUTES[n];for(const p of [.05,.35,.65,.95])put(n,a+(c-a)*p,b+(d-b)*p,0)}
put("tender-j",15.3,-22.3,0);for(const [i,a] of [[-30,-52],[37,-51],[6,-58],[47,53],[-41,55]].entries())put("dolphins-"+"abc"[i%3],a[0],a[1],0);
put("seal-b",29.2,-23.2,1.4);put("seal-a",-42.2,-28.4,1.1);put("puffins-a",-17,-28.6,10);put("puffins-b",26.6,5.6,8.3);put("cormorant",18.7,-19.9,1);put("cormorant",39.6,-15,.95);
[[-33,-22,20],[21,-27,17],[27,34,22],[-31,38,22],[4,-41,13]].forEach((a,i)=>put("gulls-"+"abc"[i%3],...a));
console.log(JSON.stringify([{w:364,h:381,items,world:{light:"",set:"",sea:2,fx:[],life:[]}}]));
