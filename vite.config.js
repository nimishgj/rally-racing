// /api goes to the local room server (npx wrangler dev, port 8787) while developing
const proxy={'/api':{target:'http://localhost:8787',ws:true}};
export default {base:'./',server:{port:5199,strictPort:true,proxy},preview:{proxy},build:{target:'es2022',chunkSizeWarningLimit:4000}}
