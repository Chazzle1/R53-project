import {W11Synth} from './engine-sound.js';
registerProcessor('w11',class extends AudioWorkletProcessor{constructor(){super();this.s=new W11Synth(sampleRate);this.port.onmessage=e=>this.s.set(e.data)}process(_,[o]){this.s.run(o[0],o[1],o[0].length);return true}});
