import * as THREE from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const gl=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const toF=a=>{const o=new Float32Array(a.count*a.itemSize);for(let i=0;i<a.count;i++)for(let k=0;k<a.itemSize;k++)o[i*a.itemSize+k]=a.getComponent(i,k);return new THREE.BufferAttribute(o,a.itemSize)};
// returns name -> {pos, parts:[{geo,mat}]} with geometry baked to plain floats. bake=false keeps the node translation separate
export async function loadParts(url,keep=[]){const g=await gl.loadAsync(url);g.scene.updateMatrixWorld(true);const out={};
 g.scene.traverse(o=>{if(!o.isMesh)return;const top=o.parent&&o.parent!==g.scene&&o.parent.parent?o.parent:o,name=(o.parent===g.scene||!o.parent.name)?o.name:o.parent.name;const geo=new THREE.BufferGeometry;for(const[k,a]of Object.entries(o.geometry.attributes))geo.setAttribute(k,toF(a));geo.setIndex(o.geometry.index);geo.applyMatrix4(o.matrixWorld);(out[name]??=[]).push({geo,mat:o.material.name})});return out}
const tl=new THREE.TextureLoader();
export const tex=(n,srgb,rep=true)=>{const t=tl.load(`assets/${n}.webp`);if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.flipY=false;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
// colour stacked over alpha -> straight-alpha RGBA texture
export async function foliage(n){const b=await createImageBitmap(await(await fetch(`assets/f_${n}.webp`)).blob(),{colorSpaceConversion:'none'}),w=b.width,h=b.height/2,c=new OffscreenCanvas(w,h*2),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(b,0,0);const d=x.getImageData(0,0,w,h*2).data,o=new Uint8Array(w*h*4);for(let i=0;i<w*h;i++){o[i*4]=d[i*4];o[i*4+1]=d[i*4+1];o[i*4+2]=d[i*4+2];o[i*4+3]=d[(i+w*h)*4]}
 const t=new THREE.DataTexture(o,w,h,THREE.RGBAFormat);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=8;t.needsUpdate=true;return t}
