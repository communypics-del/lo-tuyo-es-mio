import {hoja,parte} from '../src/copiloto.js';const S=new Set();for(const s of[1,-1])for(const o of hoja(s))S.add(o.txt);console.log(JSON.stringify([...S].map(t=>[t,parte(t)])));
