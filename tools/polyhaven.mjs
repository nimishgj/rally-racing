// Poly Haven (CC0) fetcher. usage: node tools/polyhaven.mjs preview | get
import fs from 'fs';import path from 'path';
export const M='fern_02 shrub_01 shrub_02 shrub_03 shrub_04 shrub_sorrel_01 grass_medium_01 grass_medium_02 grass_bermuda_01 rock_moss_set_01 rock_moss_set_02 boulder_01 namaqualand_boulder_02 island_tree_01 island_tree_02 island_tree_03 jacaranda_tree tree_small_02 modular_electricity_poles nettle_plant pachira_aquatica_01 weed_plant_02 root_cluster_01 calathea_orbifolia_01 periwinkle_plant searsia_lucida'.split(' ');
const T='red_laterite_soil_stones red_mud_stones red_dirt_mud_01 brown_mud_leaves_01 leafy_grass grass_path_2 forest_leaves_03 forest_ground_04 rock_face_03 mossy_rock terrain_red_01 muddy_tracks aerial_grass_rock sparse_grass eucalyptus_bark bark_brown_02 clay_roof_tiles_02 yellow_plaster corrugated_iron_02 stacked_stone_wall palm_bark excavated_soil_wall'.split(' ');
const H='kloofendal_overcast_puresky overcast_soil_puresky mud_road_puresky kloppenheim_07_puresky kloofendal_misty_morning_puresky'.split(' ');
const UA={headers:{'User-Agent':'asset-fetch/1.0'}};
export async function dl(url,file){if(fs.existsSync(file))return;for(let k=0;k<3;k++){try{const r=await fetch(url,{...UA,signal:AbortSignal.timeout(90000)});if(!r.ok)throw Error(r.status+' '+url);fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,Buffer.from(await r.arrayBuffer()));return}catch(e){if(k==2)console.log('FAIL',file,e.message)}}}
export async function pool(jobs,n=12){let i=0;await Promise.all(Array.from({length:n},async()=>{while(i<jobs.length)await jobs[i++]()}))}
if(process.argv[2]=='preview'){
 await pool([...M,...T,...H].flatMap(a=>[()=>dl(`https://cdn.polyhaven.com/asset_img/thumbs/${a}.png?width=200&height=200`,`raw/thumbs/${a}.png`),()=>dl(`https://api.polyhaven.com/files/${a}`,`raw/info/${a}.json`)]));
 const m=JSON.parse(fs.readFileSync('raw/models.json'));
 for(const a of M){const g=JSON.parse(fs.readFileSync(`raw/info/${a}.json`)).gltf['1k'].gltf;console.log(a,'poly',m[a]?.polycount,'MB',((g.size+Object.values(g.include).reduce((s,i)=>s+i.size,0))/1e6).toFixed(1))}
}
if(process.argv[2]=='get'){
 const jobs=[];let bytes=0;const info=a=>JSON.parse(fs.readFileSync(`raw/info/${a}.json`));
 const add=(o,f)=>{bytes+=o.size;jobs.push(()=>dl(o.url,f))};
 const g2='red_laterite_soil_stones red_mud_stones brown_mud_leaves_01 sparse_grass forest_leaves_03 mossy_rock'.split(' ');
 const g1='eucalyptus_bark bark_brown_02 palm_bark clay_roof_tiles_02 yellow_plaster corrugated_iron_02 stacked_stone_wall'.split(' ');
 for(const [l,r] of [[g2,'2k'],[g1,'1k']])for(const a of l){const f=info(a);for(const m of ['Diffuse','nor_gl','arm','Displacement'])if(f[m])add(f[m][r].jpg,`raw/tex/${a}_${m}.jpg`)}
 for(const a of 'fern_02 shrub_04 shrub_sorrel_01 searsia_lucida weed_plant_02 calathea_orbifolia_01 nettle_plant pachira_aquatica_01 rock_moss_set_01 rock_moss_set_02 boulder_01 grass_medium_01 modular_electricity_poles tree_small_02'.split(' ')){const g=info(a).gltf['1k'].gltf;add(g,`raw/models/${a}/${a}.gltf`);for(const [k,v] of Object.entries(g.include))add(v,`raw/models/${a}/${k}`)}
 const h=info('kloofendal_overcast_puresky');add(h.hdri['2k'].hdr,'raw/sky.hdr');
 console.log('files',jobs.length,'MB',(bytes/1e6).toFixed(0));if(bytes>300e6)process.exit(1);
 await pool(jobs,16);console.log('done');
}
