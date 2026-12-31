import {hoja,LISTA} from '../src/copiloto.js';for(const s of[1,-1])for(const o of hoja(s))console.log('@'+o.txt);if(process.env.L)console.log(JSON.stringify(LISTA()))
