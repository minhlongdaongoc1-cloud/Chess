// Module A: beats 0-12 (leaf = lung, fruit = heart, vessel = river) and 41-46 (every child is a forest that walks).
import leaf,{bokehTex,netTex} from './a_leaf.js';
import fruit from './a_fruit.js';
import vessel from './a_vessel.js';
import delta from './a_delta.js';
import child from './a_child.js';
export default async eng=>{const bt=bokehTex(eng),tN=netTex(eng);return[leaf(eng,bt,tN),fruit(eng,bt),vessel(eng,tN),...delta(eng,tN),child(eng)]};
