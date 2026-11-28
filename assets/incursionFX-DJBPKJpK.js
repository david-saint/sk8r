import{e as z,ad as He,f as ze,aD as Re,aE as E,aF as Se,a as oe,aG as Te,aH as Ce,aI as Xe,aA as Qe,i as W,V as X,A as ae,j as de,aJ as je,ao as Ze,aK as Ke,aL as qe,aM as $e,aN as Je,az as Be,aO as et,aP as tt,c as We,as as De,G as ue,D as k,n as he,C as ot,o as Ge,d as fe,au as be,h as at,b as st,B as ne,aQ as ye,S as Ue,ab as ke,av as it,x as rt,ay as nt,aB as lt,E as Fe,aC as ct,z as ut,aR as ht,aw as ft}from"./three-BTiEVAQ0.js";const Ne={name:"CopyShader",uniforms:{tDiffuse:{value:null},opacity:{value:1}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform float opacity;

		uniform sampler2D tDiffuse;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );
			gl_FragColor = opacity * texel;


		}`};class ge{constructor(){this.isPass=!0,this.enabled=!0,this.needsSwap=!0,this.clear=!1,this.renderToScreen=!1}setSize(){}render(){console.error("THREE.Pass: .render() must be implemented in derived pass.")}dispose(){}}const dt=new He(-1,1,1,-1,0,1);class pt extends ze{constructor(){super(),this.setAttribute("position",new Re([-1,3,0,-1,-1,0,3,-1,0],3)),this.setAttribute("uv",new Re([0,2,0,0,2,0],2))}}const mt=new pt;class Ae{constructor(e){this._mesh=new z(mt,e)}dispose(){this._mesh.geometry.dispose()}render(e){e.render(this._mesh,dt)}get material(){return this._mesh.material}set material(e){this._mesh.material=e}}class vt extends ge{constructor(e,o){super(),this.textureID=o!==void 0?o:"tDiffuse",e instanceof E?(this.uniforms=e.uniforms,this.material=e):e&&(this.uniforms=Se.clone(e.uniforms),this.material=new E({name:e.name!==void 0?e.name:"unspecified",defines:Object.assign({},e.defines),uniforms:this.uniforms,vertexShader:e.vertexShader,fragmentShader:e.fragmentShader})),this.fsQuad=new Ae(this.material)}render(e,o,r){this.uniforms[this.textureID]&&(this.uniforms[this.textureID].value=r.texture),this.fsQuad.material=this.material,this.renderToScreen?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(o),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this.fsQuad.render(e))}dispose(){this.material.dispose(),this.fsQuad.dispose()}}class Ee extends ge{constructor(e,o){super(),this.scene=e,this.camera=o,this.clear=!0,this.needsSwap=!1,this.inverse=!1}render(e,o,r){const a=e.getContext(),t=e.state;t.buffers.color.setMask(!1),t.buffers.depth.setMask(!1),t.buffers.color.setLocked(!0),t.buffers.depth.setLocked(!0);let n,h;this.inverse?(n=0,h=1):(n=1,h=0),t.buffers.stencil.setTest(!0),t.buffers.stencil.setOp(a.REPLACE,a.REPLACE,a.REPLACE),t.buffers.stencil.setFunc(a.ALWAYS,n,4294967295),t.buffers.stencil.setClear(h),t.buffers.stencil.setLocked(!0),e.setRenderTarget(r),this.clear&&e.clear(),e.render(this.scene,this.camera),e.setRenderTarget(o),this.clear&&e.clear(),e.render(this.scene,this.camera),t.buffers.color.setLocked(!1),t.buffers.depth.setLocked(!1),t.buffers.color.setMask(!0),t.buffers.depth.setMask(!0),t.buffers.stencil.setLocked(!1),t.buffers.stencil.setFunc(a.EQUAL,1,4294967295),t.buffers.stencil.setOp(a.KEEP,a.KEEP,a.KEEP),t.buffers.stencil.setLocked(!0)}}class gt extends ge{constructor(){super(),this.needsSwap=!1}render(e){e.state.buffers.stencil.setLocked(!1),e.state.buffers.stencil.setTest(!1)}}class wt{constructor(e,o){if(this.renderer=e,this._pixelRatio=e.getPixelRatio(),o===void 0){const r=e.getSize(new oe);this._width=r.width,this._height=r.height,o=new Te(this._width*this._pixelRatio,this._height*this._pixelRatio,{type:Ce}),o.texture.name="EffectComposer.rt1"}else this._width=o.width,this._height=o.height;this.renderTarget1=o,this.renderTarget2=o.clone(),this.renderTarget2.texture.name="EffectComposer.rt2",this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2,this.renderToScreen=!0,this.passes=[],this.copyPass=new vt(Ne),this.copyPass.material.blending=Xe,this.clock=new Qe}swapBuffers(){const e=this.readBuffer;this.readBuffer=this.writeBuffer,this.writeBuffer=e}addPass(e){this.passes.push(e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}insertPass(e,o){this.passes.splice(o,0,e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}removePass(e){const o=this.passes.indexOf(e);o!==-1&&this.passes.splice(o,1)}isLastEnabledPass(e){for(let o=e+1;o<this.passes.length;o++)if(this.passes[o].enabled)return!1;return!0}render(e){e===void 0&&(e=this.clock.getDelta());const o=this.renderer.getRenderTarget();let r=!1;for(let a=0,t=this.passes.length;a<t;a++){const n=this.passes[a];if(n.enabled!==!1){if(n.renderToScreen=this.renderToScreen&&this.isLastEnabledPass(a),n.render(this.renderer,this.writeBuffer,this.readBuffer,e,r),n.needsSwap){if(r){const h=this.renderer.getContext(),f=this.renderer.state.buffers.stencil;f.setFunc(h.NOTEQUAL,1,4294967295),this.copyPass.render(this.renderer,this.writeBuffer,this.readBuffer,e),f.setFunc(h.EQUAL,1,4294967295)}this.swapBuffers()}Ee!==void 0&&(n instanceof Ee?r=!0:n instanceof gt&&(r=!1))}}this.renderer.setRenderTarget(o)}reset(e){if(e===void 0){const o=this.renderer.getSize(new oe);this._pixelRatio=this.renderer.getPixelRatio(),this._width=o.width,this._height=o.height,e=this.renderTarget1.clone(),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.renderTarget1=e,this.renderTarget2=e.clone(),this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2}setSize(e,o){this._width=e,this._height=o;const r=this._width*this._pixelRatio,a=this._height*this._pixelRatio;this.renderTarget1.setSize(r,a),this.renderTarget2.setSize(r,a);for(let t=0;t<this.passes.length;t++)this.passes[t].setSize(r,a)}setPixelRatio(e){this._pixelRatio=e,this.setSize(this._width,this._height)}dispose(){this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.copyPass.dispose()}}class xt extends ge{constructor(e,o,r=null,a=null,t=null){super(),this.scene=e,this.camera=o,this.overrideMaterial=r,this.clearColor=a,this.clearAlpha=t,this.clear=!0,this.clearDepth=!1,this.needsSwap=!1,this._oldClearColor=new W}render(e,o,r){const a=e.autoClear;e.autoClear=!1;let t,n;this.overrideMaterial!==null&&(n=this.scene.overrideMaterial,this.scene.overrideMaterial=this.overrideMaterial),this.clearColor!==null&&(e.getClearColor(this._oldClearColor),e.setClearColor(this.clearColor,e.getClearAlpha())),this.clearAlpha!==null&&(t=e.getClearAlpha(),e.setClearAlpha(this.clearAlpha)),this.clearDepth==!0&&e.clearDepth(),e.setRenderTarget(this.renderToScreen?null:r),this.clear===!0&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),e.render(this.scene,this.camera),this.clearColor!==null&&e.setClearColor(this._oldClearColor),this.clearAlpha!==null&&e.setClearAlpha(t),this.overrideMaterial!==null&&(this.scene.overrideMaterial=n),e.autoClear=a}}const yt={uniforms:{tDiffuse:{value:null},luminosityThreshold:{value:1},smoothWidth:{value:1},defaultColor:{value:new W(0)},defaultOpacity:{value:0}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform sampler2D tDiffuse;
		uniform vec3 defaultColor;
		uniform float defaultOpacity;
		uniform float luminosityThreshold;
		uniform float smoothWidth;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );

			float v = luminance( texel.xyz );

			vec4 outputColor = vec4( defaultColor.rgb, defaultOpacity );

			float alpha = smoothstep( luminosityThreshold, luminosityThreshold + smoothWidth, v );

			gl_FragColor = mix( outputColor, texel, alpha );

		}`};class ve extends ge{constructor(e,o,r,a){super(),this.strength=o!==void 0?o:1,this.radius=r,this.threshold=a,this.resolution=e!==void 0?new oe(e.x,e.y):new oe(256,256),this.clearColor=new W(0,0,0),this.renderTargetsHorizontal=[],this.renderTargetsVertical=[],this.nMips=5;let t=Math.round(this.resolution.x/2),n=Math.round(this.resolution.y/2);this.renderTargetBright=new Te(t,n,{type:Ce}),this.renderTargetBright.texture.name="UnrealBloomPass.bright",this.renderTargetBright.texture.generateMipmaps=!1;for(let C=0;C<this.nMips;C++){const D=new Te(t,n,{type:Ce});D.texture.name="UnrealBloomPass.h"+C,D.texture.generateMipmaps=!1,this.renderTargetsHorizontal.push(D);const p=new Te(t,n,{type:Ce});p.texture.name="UnrealBloomPass.v"+C,p.texture.generateMipmaps=!1,this.renderTargetsVertical.push(p),t=Math.round(t/2),n=Math.round(n/2)}const h=yt;this.highPassUniforms=Se.clone(h.uniforms),this.highPassUniforms.luminosityThreshold.value=a,this.highPassUniforms.smoothWidth.value=.01,this.materialHighPassFilter=new E({uniforms:this.highPassUniforms,vertexShader:h.vertexShader,fragmentShader:h.fragmentShader}),this.separableBlurMaterials=[];const f=[3,5,7,9,11];t=Math.round(this.resolution.x/2),n=Math.round(this.resolution.y/2);for(let C=0;C<this.nMips;C++)this.separableBlurMaterials.push(this.getSeperableBlurMaterial(f[C])),this.separableBlurMaterials[C].uniforms.invSize.value=new oe(1/t,1/n),t=Math.round(t/2),n=Math.round(n/2);this.compositeMaterial=this.getCompositeMaterial(this.nMips),this.compositeMaterial.uniforms.blurTexture1.value=this.renderTargetsVertical[0].texture,this.compositeMaterial.uniforms.blurTexture2.value=this.renderTargetsVertical[1].texture,this.compositeMaterial.uniforms.blurTexture3.value=this.renderTargetsVertical[2].texture,this.compositeMaterial.uniforms.blurTexture4.value=this.renderTargetsVertical[3].texture,this.compositeMaterial.uniforms.blurTexture5.value=this.renderTargetsVertical[4].texture,this.compositeMaterial.uniforms.bloomStrength.value=o,this.compositeMaterial.uniforms.bloomRadius.value=.1;const w=[1,.8,.6,.4,.2];this.compositeMaterial.uniforms.bloomFactors.value=w,this.bloomTintColors=[new X(1,1,1),new X(1,1,1),new X(1,1,1),new X(1,1,1),new X(1,1,1)],this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors;const m=Ne;this.copyUniforms=Se.clone(m.uniforms),this.blendMaterial=new E({uniforms:this.copyUniforms,vertexShader:m.vertexShader,fragmentShader:m.fragmentShader,blending:ae,depthTest:!1,depthWrite:!1,transparent:!0}),this.enabled=!0,this.needsSwap=!1,this._oldClearColor=new W,this.oldClearAlpha=1,this.basic=new de,this.fsQuad=new Ae(null)}dispose(){for(let e=0;e<this.renderTargetsHorizontal.length;e++)this.renderTargetsHorizontal[e].dispose();for(let e=0;e<this.renderTargetsVertical.length;e++)this.renderTargetsVertical[e].dispose();this.renderTargetBright.dispose();for(let e=0;e<this.separableBlurMaterials.length;e++)this.separableBlurMaterials[e].dispose();this.compositeMaterial.dispose(),this.blendMaterial.dispose(),this.basic.dispose(),this.fsQuad.dispose()}setSize(e,o){let r=Math.round(e/2),a=Math.round(o/2);this.renderTargetBright.setSize(r,a);for(let t=0;t<this.nMips;t++)this.renderTargetsHorizontal[t].setSize(r,a),this.renderTargetsVertical[t].setSize(r,a),this.separableBlurMaterials[t].uniforms.invSize.value=new oe(1/r,1/a),r=Math.round(r/2),a=Math.round(a/2)}render(e,o,r,a,t){e.getClearColor(this._oldClearColor),this.oldClearAlpha=e.getClearAlpha();const n=e.autoClear;e.autoClear=!1,e.setClearColor(this.clearColor,0),t&&e.state.buffers.stencil.setTest(!1),this.renderToScreen&&(this.fsQuad.material=this.basic,this.basic.map=r.texture,e.setRenderTarget(null),e.clear(),this.fsQuad.render(e)),this.highPassUniforms.tDiffuse.value=r.texture,this.highPassUniforms.luminosityThreshold.value=this.threshold,this.fsQuad.material=this.materialHighPassFilter,e.setRenderTarget(this.renderTargetBright),e.clear(),this.fsQuad.render(e);let h=this.renderTargetBright;for(let f=0;f<this.nMips;f++)this.fsQuad.material=this.separableBlurMaterials[f],this.separableBlurMaterials[f].uniforms.colorTexture.value=h.texture,this.separableBlurMaterials[f].uniforms.direction.value=ve.BlurDirectionX,e.setRenderTarget(this.renderTargetsHorizontal[f]),e.clear(),this.fsQuad.render(e),this.separableBlurMaterials[f].uniforms.colorTexture.value=this.renderTargetsHorizontal[f].texture,this.separableBlurMaterials[f].uniforms.direction.value=ve.BlurDirectionY,e.setRenderTarget(this.renderTargetsVertical[f]),e.clear(),this.fsQuad.render(e),h=this.renderTargetsVertical[f];this.fsQuad.material=this.compositeMaterial,this.compositeMaterial.uniforms.bloomStrength.value=this.strength,this.compositeMaterial.uniforms.bloomRadius.value=this.radius,this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors,e.setRenderTarget(this.renderTargetsHorizontal[0]),e.clear(),this.fsQuad.render(e),this.fsQuad.material=this.blendMaterial,this.copyUniforms.tDiffuse.value=this.renderTargetsHorizontal[0].texture,t&&e.state.buffers.stencil.setTest(!0),this.renderToScreen?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(r),this.fsQuad.render(e)),e.setClearColor(this._oldClearColor,this.oldClearAlpha),e.autoClear=n}getSeperableBlurMaterial(e){const o=[];for(let r=0;r<e;r++)o.push(.39894*Math.exp(-.5*r*r/(e*e))/e);return new E({defines:{KERNEL_RADIUS:e},uniforms:{colorTexture:{value:null},invSize:{value:new oe(.5,.5)},direction:{value:new oe(.5,.5)},gaussianCoefficients:{value:o}},vertexShader:`varying vec2 vUv;
				void main() {
					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
				}`,fragmentShader:`#include <common>
				varying vec2 vUv;
				uniform sampler2D colorTexture;
				uniform vec2 invSize;
				uniform vec2 direction;
				uniform float gaussianCoefficients[KERNEL_RADIUS];

				void main() {
					float weightSum = gaussianCoefficients[0];
					vec3 diffuseSum = texture2D( colorTexture, vUv ).rgb * weightSum;
					for( int i = 1; i < KERNEL_RADIUS; i ++ ) {
						float x = float(i);
						float w = gaussianCoefficients[i];
						vec2 uvOffset = direction * invSize * x;
						vec3 sample1 = texture2D( colorTexture, vUv + uvOffset ).rgb;
						vec3 sample2 = texture2D( colorTexture, vUv - uvOffset ).rgb;
						diffuseSum += (sample1 + sample2) * w;
						weightSum += 2.0 * w;
					}
					gl_FragColor = vec4(diffuseSum/weightSum, 1.0);
				}`})}getCompositeMaterial(e){return new E({defines:{NUM_MIPS:e},uniforms:{blurTexture1:{value:null},blurTexture2:{value:null},blurTexture3:{value:null},blurTexture4:{value:null},blurTexture5:{value:null},bloomStrength:{value:1},bloomFactors:{value:null},bloomTintColors:{value:null},bloomRadius:{value:0}},vertexShader:`varying vec2 vUv;
				void main() {
					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
				}`,fragmentShader:`varying vec2 vUv;
				uniform sampler2D blurTexture1;
				uniform sampler2D blurTexture2;
				uniform sampler2D blurTexture3;
				uniform sampler2D blurTexture4;
				uniform sampler2D blurTexture5;
				uniform float bloomStrength;
				uniform float bloomRadius;
				uniform float bloomFactors[NUM_MIPS];
				uniform vec3 bloomTintColors[NUM_MIPS];

				float lerpBloomFactor(const in float factor) {
					float mirrorFactor = 1.2 - factor;
					return mix(factor, mirrorFactor, bloomRadius);
				}

				void main() {
					gl_FragColor = bloomStrength * ( lerpBloomFactor(bloomFactors[0]) * vec4(bloomTintColors[0], 1.0) * texture2D(blurTexture1, vUv) +
						lerpBloomFactor(bloomFactors[1]) * vec4(bloomTintColors[1], 1.0) * texture2D(blurTexture2, vUv) +
						lerpBloomFactor(bloomFactors[2]) * vec4(bloomTintColors[2], 1.0) * texture2D(blurTexture3, vUv) +
						lerpBloomFactor(bloomFactors[3]) * vec4(bloomTintColors[3], 1.0) * texture2D(blurTexture4, vUv) +
						lerpBloomFactor(bloomFactors[4]) * vec4(bloomTintColors[4], 1.0) * texture2D(blurTexture5, vUv) );
				}`})}}ve.BlurDirectionX=new oe(1,0);ve.BlurDirectionY=new oe(0,1);const Mt={name:"OutputShader",uniforms:{tDiffuse:{value:null},toneMappingExposure:{value:1}},vertexShader:`
		precision highp float;

		uniform mat4 modelViewMatrix;
		uniform mat4 projectionMatrix;

		attribute vec3 position;
		attribute vec2 uv;

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`
	
		precision highp float;

		uniform sampler2D tDiffuse;

		#include <tonemapping_pars_fragment>
		#include <colorspace_pars_fragment>

		varying vec2 vUv;

		void main() {

			gl_FragColor = texture2D( tDiffuse, vUv );

			// tone mapping

			#ifdef LINEAR_TONE_MAPPING

				gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );

			#elif defined( REINHARD_TONE_MAPPING )

				gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );

			#elif defined( CINEON_TONE_MAPPING )

				gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );

			#elif defined( ACES_FILMIC_TONE_MAPPING )

				gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );

			#elif defined( AGX_TONE_MAPPING )

				gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );

			#elif defined( NEUTRAL_TONE_MAPPING )

				gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );

			#endif

			// color space

			#ifdef SRGB_TRANSFER

				gl_FragColor = sRGBTransferOETF( gl_FragColor );

			#endif

		}`};class bt extends ge{constructor(){super();const e=Mt;this.uniforms=Se.clone(e.uniforms),this.material=new je({name:e.name,uniforms:this.uniforms,vertexShader:e.vertexShader,fragmentShader:e.fragmentShader}),this.fsQuad=new Ae(this.material),this._outputColorSpace=null,this._toneMapping=null}render(e,o,r){this.uniforms.tDiffuse.value=r.texture,this.uniforms.toneMappingExposure.value=e.toneMappingExposure,(this._outputColorSpace!==e.outputColorSpace||this._toneMapping!==e.toneMapping)&&(this._outputColorSpace=e.outputColorSpace,this._toneMapping=e.toneMapping,this.material.defines={},Ze.getTransfer(this._outputColorSpace)===Ke&&(this.material.defines.SRGB_TRANSFER=""),this._toneMapping===qe?this.material.defines.LINEAR_TONE_MAPPING="":this._toneMapping===$e?this.material.defines.REINHARD_TONE_MAPPING="":this._toneMapping===Je?this.material.defines.CINEON_TONE_MAPPING="":this._toneMapping===Be?this.material.defines.ACES_FILMIC_TONE_MAPPING="":this._toneMapping===et?this.material.defines.AGX_TONE_MAPPING="":this._toneMapping===tt&&(this.material.defines.NEUTRAL_TONE_MAPPING=""),this.material.needsUpdate=!0),this.renderToScreen===!0?(e.setRenderTarget(null),this.fsQuad.render(e)):(e.setRenderTarget(o),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this.fsQuad.render(e))}dispose(){this.material.dispose(),this.fsQuad.dispose()}}const Tt=`
varying vec3 vWorldPos;

void main() {
  vec4 worldPosition = modelMatrix * vec4(position, 1.0);
  vWorldPos = worldPosition.xyz;
  gl_Position = projectionMatrix * viewMatrix * worldPosition;
}
`,Ct=`
uniform float uTime;
uniform float uFissureIntensity;

varying vec3 vWorldPos;

// Fast 2D hash & value noise (lean for integrated GPU)
float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2D(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm3(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
  for (int i = 0; i < 3; i++) {
    v += a * noise2D(p);
    p = rot * p * 2.05 + vec2(17.1, 31.7);
    a *= 0.5;
  }
  return v;
}

// Sharp angular piecewise zig-zag for the Incursion sky lightning fissure
// Direct tribute to the bold angular lightning tear in the trailer!
float zigzag(float t) {
  float tri1 = abs(fract(t * 0.55 + 0.12) * 2.0 - 1.0) - 0.5;
  float tri2 = abs(fract(t * 1.25 + 0.41) * 2.0 - 1.0) - 0.5;
  float tri3 = abs(fract(t * 2.85 + 0.19) * 2.0 - 1.0) - 0.5;
  return tri1 * 0.15 + tri2 * 0.062 + tri3 * 0.024;
}

void main() {
  vec3 dir = normalize(vWorldPos);
  float y = dir.y;
  float absY = max(y, 0.0);

  float azimuth = atan(dir.x, -dir.z); // 0 at -Z (North hero vista)
  float horizonMask = smoothstep(-0.07, 0.05, y);

  // -------------------------------------------------------
  // 1. CENTER INCURSION SKY-FISSURE GEOMETRY (X ≈ 0)
  // -------------------------------------------------------
  float fissureArc = smoothstep(-0.42, 0.35, -dir.z + absY * 0.65);
  float fissureHeightMask = smoothstep(-0.02, 0.06, y) * smoothstep(0.99, 0.72, absY * 0.45 + max(dir.z, 0.0) * 0.75);

  float zig = zigzag(y * 3.1 + dir.z * 0.3) + 0.009 * sin(y * 22.0 - uTime * 2.8);
  float heroBend = sin(y * 4.8 - 0.55) * 0.036 * smoothstep(0.05, 0.65, y);
  float crackCenter = zig + heroBend;

  float seamDelta = dir.x - crackCenter;
  float seamDist = abs(seamDelta);

  // Reality split factor: 0.0 = West Emerald/Violet, 1.0 = East Golden/Apricot
  float sideMix = smoothstep(-0.09, 0.09, seamDelta);

  // -------------------------------------------------------
  // 2. WEST SKY (TRUE LINEAR SPACE): Deep Emerald-Teal Twilight + Violet Nebula
  //    #0c2a32 -> #1e4d52 -> #46736c converted to linear RGB
  // -------------------------------------------------------
  vec3 westZenith  = vec3(0.005, 0.024, 0.036); // #0c2a32 deep cosmic emerald twilight
  vec3 westMid     = vec3(0.016, 0.074, 0.086); // #1e4d52 stormy emerald-teal
  vec3 westHorizon = vec3(0.068, 0.168, 0.152); // #46736c misty jade horizon
  vec3 westBelow   = vec3(0.012, 0.034, 0.040);

  vec3 westSky = mix(westHorizon, westMid, smoothstep(0.0, 0.28, absY));
  westSky = mix(westSky, westZenith, smoothstep(0.24, 0.80, absY));
  westSky = mix(westBelow, westSky, horizonMask);

  // Swirling luminous cosmic violet-teal nebula clouds overhead on West
  vec2 nebulaUV = vec2(azimuth * 1.9, y * 3.4) + vec2(uTime * 0.008, -uTime * 0.004);
  float nebWarp = fbm3(nebulaUV * 1.45);
  float neb = fbm3(nebulaUV * 2.15 + vec2(nebWarp * 1.65, -nebWarp * 1.25));
  float nebMask = smoothstep(0.36, 0.78, neb) * smoothstep(0.08, 0.44, y);
  vec3 violetNebula = vec3(0.145, 0.032, 0.280); // Rich luminous cosmic violet
  vec3 tealNebula   = vec3(0.026, 0.190, 0.175); // Luminous emerald nebula
  westSky += mix(tealNebula, violetNebula, smoothstep(0.34, 0.70, nebWarp)) * nebMask * 0.72;

  // Misty stormy cloud strata closer to horizon on West
  vec2 cloudUV_W = vec2(azimuth * 2.5 + uTime * 0.006, y * 6.8);
  float cloudsW = fbm3(cloudUV_W + vec2(0.0, nebWarp * 0.35));
  float cloudBandW = smoothstep(0.42, 0.76, cloudsW) * smoothstep(0.01, 0.14, y) * smoothstep(0.55, 0.18, y);
  westSky = mix(westSky, vec3(0.082, 0.185, 0.178), cloudBandW * 0.55);

  // Atmospheric emerald glow halo behind West Emerald Portal (-240, 125, -340)
  vec3 westPortalDir = normalize(vec3(-240.0, 125.0, -340.0));
  float wPortalGlow = pow(max(dot(dir, westPortalDir), 0.0), 9.0);
  westSky += vec3(0.032, 0.185, 0.165) * wPortalGlow * 0.75;

  // -------------------------------------------------------
  // 3. EAST SKY (TRUE LINEAR SPACE): Warm Golden-Apricot Sunset + Cumulus
  //    #2b1e34 -> #b85d38 -> #f4a852 -> #ffd384 converted to linear RGB (kept < 0.72 so no bloom washout)
  // -------------------------------------------------------
  vec3 eastZenith  = vec3(0.030, 0.016, 0.046); // #2b1e34 twilight plum zenith
  vec3 eastUpper   = vec3(0.285, 0.072, 0.030); // #b85d38 deep sunset terracotta
  vec3 eastLower   = vec3(0.540, 0.220, 0.056); // #f4a852 radiant sunset amber-gold
  vec3 eastHorizon = vec3(0.680, 0.390, 0.135); // #ffd384 glowing warm peach horizon
  vec3 eastBelow   = vec3(0.115, 0.055, 0.030);

  vec3 eastSky = mix(eastHorizon, eastLower, smoothstep(0.0, 0.16, absY));
  eastSky = mix(eastSky, eastUpper, smoothstep(0.14, 0.44, absY));
  eastSky = mix(eastSky, eastZenith, smoothstep(0.40, 0.86, absY));
  eastSky = mix(eastBelow, eastSky, horizonMask);

  // Soft painted sunlit cumulus cloud bands on East
  vec2 cloudUV_E = vec2(azimuth * 2.2 - uTime * 0.007, y * 5.8);
  float cBase = fbm3(cloudUV_E);
  float cDetail = fbm3(cloudUV_E * 2.4 + vec2(3.4, 1.2));
  float cumulus = smoothstep(0.40, 0.73, cBase * 0.68 + cDetail * 0.38);
  float cumulusBand = cumulus * smoothstep(0.02, 0.14, y) * smoothstep(0.56, 0.18, y);
  vec3 cloudLit   = vec3(0.72, 0.38, 0.14); // Warm sunlit apricot rim
  vec3 cloudShade = vec3(0.22, 0.068, 0.048); // Deep rose-terracotta cloud underside
  vec3 cumulusCol = mix(cloudShade, cloudLit, smoothstep(0.32, 0.72, cDetail));
  eastSky = mix(eastSky, cumulusCol, cumulusBand * 0.62);

  // Radiant golden atmospheric glow behind East Golden Ring Megastructure (240, 130, -340)
  vec3 eastPortalDir = normalize(vec3(240.0, 130.0, -340.0));
  float ePortalGlow = pow(max(dot(dir, eastPortalDir), 0.0), 7.5);
  eastSky += vec3(0.42, 0.19, 0.05) * ePortalGlow * 0.65;

  // -------------------------------------------------------
  // 4. BLEND REALITIES + CRISP COSMIC STARS
  // -------------------------------------------------------
  vec3 skyColor = mix(westSky, eastSky, sideMix);

  if (y > 0.15) {
    vec2 starGrid = floor(vec2(azimuth * 90.0, y * 140.0));
    float starRnd = hash21(starGrid);
    if (starRnd > 0.991) {
      vec2 starFrac = fract(vec2(azimuth * 90.0, y * 140.0)) - 0.5;
      float starDot = smoothstep(0.26, 0.0, length(starFrac));
      float twinkle = 0.55 + 0.45 * sin(uTime * 2.6 + starRnd * 90.0);
      float starVis = smoothstep(0.15, 0.50, y) * mix(1.0, 0.35, sideMix);
      skyColor += vec3(0.75, 0.88, 1.0) * starDot * twinkle * starVis * 0.65;
    }
  }

  // -------------------------------------------------------
  // 5. ANIMATED JAGGED LIGHTNING INCURSION SKY-FISSURE (HDR BLOOM!)
  // -------------------------------------------------------
  float pulse = 0.88 + 0.12 * sin(uTime * 3.4 - y * 9.0) + 0.06 * sin(uTime * 8.4 + y * 21.0);
  float crackVis = fissureArc * fissureHeightMask * uFissureIntensity;

  float widthProfile = mix(0.65, 1.25, smoothstep(0.02, 0.30, y) * smoothstep(0.95, 0.36, y));
  float crackNoise = noise2D(vec2(y * 18.0 - uTime * 1.4, seamDelta * 12.0));

  // Crisp razor-sharp blazing golden-white lightning core (> 1.0 HDR so ONLY the crack blooms!)
  float coreWidth = 0.0058 * widthProfile * (0.82 + 0.36 * crackNoise);
  float innerCore = smoothstep(coreWidth, coreWidth * 0.14, seamDist);

  // Tight fiery rim right around the crack
  float tightGlow = exp(-seamDist / (0.017 * widthProfile)) * (0.78 + 0.22 * crackNoise);

  // Subtle cosmic light scatter into nearby clouds: electric violet on West, warm amber on East
  float wideGlow = exp(-seamDist / (0.11 * widthProfile));
  float westEdge = wideGlow * smoothstep(0.05, -0.04, seamDelta);
  float eastEdge = wideGlow * smoothstep(-0.05, 0.04, seamDelta);

  // Branching jagged sparks flaking off near sharp fissure bends
  float branchOffset = seamDelta - 0.024 * sin(y * 17.0 + 1.1) * cos(y * 7.0);
  float branchLine = smoothstep(0.0036, 0.0006, abs(branchOffset))
                   * smoothstep(0.58, 0.85, noise2D(vec2(y * 11.0, uTime * 0.6)));

  vec3 coreColor   = vec3(2.40, 1.85, 0.92); // Blazing golden-white HDR lightning
  vec3 goldColor   = vec3(1.15, 0.44, 0.06); // Deep blazing solar amber
  vec3 violetColor = vec3(0.62, 0.10, 1.25); // Electric incursion violet

  vec3 fissureLight =
      coreColor * innerCore * 1.10
    + mix(violetColor, goldColor, smoothstep(-0.012, 0.012, seamDelta)) * tightGlow * 0.88
    + violetColor * westEdge * 0.24
    + goldColor * eastEdge * 0.24
    + mix(violetColor, coreColor, 0.60) * branchLine * 0.70;

  skyColor += fissureLight * crackVis * pulse;

  // Soft horizon atmospheric depth band harmonizing seamlessly with luminous FogExp2
  float mistBand = exp(-abs(y) * 14.0) * 0.38;
  vec3 horizonMistColor = mix(vec3(0.052, 0.162, 0.182), vec3(0.41, 0.225, 0.105), sideMix);
  skyColor = mix(skyColor, horizonMistColor, mistBand);

  gl_FragColor = vec4(skyColor, 1.0);
}
`;function St(s){const e={uTime:{value:0},uFissureIntensity:{value:1}},o=new E({name:"IncursionSkyMaterial",vertexShader:Tt,fragmentShader:Ct,uniforms:e,side:We,depthWrite:!1,fog:!1,toneMapped:!0}),r=new De(650,48,32),a=new z(r,o);return a.name="FX_IncursionSkyDome",a.frustumCulled=!1,a.renderOrder=-100,s.add(a),{mesh:a,uniforms:e,update(t){e.uTime.value=t},dispose(){r.dispose(),o.dispose(),s.remove(a)}}}const ce=`
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`,Pt=`
uniform float uTime;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p);
  if (r > 1.0) discard;

  float angle = atan(p.y, p.x);

  // Deep swirling emerald-cyan vortex clouds
  float swirl1 = noise2(vec2(angle * 3.0 + r * 5.5 - uTime * 0.72, r * 4.2 - uTime * 0.45));
  float swirl2 = noise2(vec2(angle * 5.0 - r * 7.2 + uTime * 0.52, r * 6.5 + uTime * 0.32));
  float rings = 0.5 + 0.5 * sin(r * 24.0 - uTime * 2.6 + swirl1 * 2.6);

  // Tight glowing mint-emerald center core surrounded by rich deep jade vortex tunnel
  float core = exp(-r * r * 14.0);
  float innerRing = smoothstep(0.62, 0.38, r) * smoothstep(0.14, 0.30, r);
  float outerFade = smoothstep(1.0, 0.56, r);
  float pulse = 0.90 + 0.10 * sin(uTime * 2.1);

  vec3 abyssTeal = vec3(0.008, 0.065, 0.072);
  vec3 emerald   = vec3(0.045, 0.420, 0.320);
  vec3 mintCore  = vec3(0.85, 1.75, 1.38); // HDR mint-white center bloom

  vec3 col = mix(abyssTeal, emerald, swirl1 * 0.62 + swirl2 * 0.38);
  col += vec3(0.08, 0.65, 0.52) * rings * innerRing * 0.68;
  col += mintCore * core * 1.15;

  // Crisp glowing aperture ring rim
  float rim = smoothstep(0.88, 0.76, r) * smoothstep(0.62, 0.78, r);
  col += vec3(0.18, 0.92, 0.80) * rim * (0.55 + 0.45 * swirl2);

  float alpha = outerFade * (0.76 + 0.24 * core + 0.20 * rim);
  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.96));
}
`,_t=`
uniform float uTime;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p);
  if (r > 1.0) discard;

  float angle = atan(p.y, p.x);
  float n1 = noise2(vec2(angle * 4.0 - uTime * 0.38, r * 4.5 - uTime * 0.28));
  float n2 = noise2(vec2(angle * 7.0 + uTime * 0.26, r * 7.0));

  float sunCore = exp(-r * r * 11.5);
  float warmRing = smoothstep(0.88, 0.62, r) * smoothstep(0.32, 0.56, r);
  float concentric = 0.5 + 0.5 * sin(r * 26.0 - uTime * 1.9);
  float pulse = 0.92 + 0.08 * sin(uTime * 1.8);

  vec3 deepAmber = vec3(0.32, 0.11, 0.028);
  vec3 warmGold  = vec3(0.76, 0.35, 0.085);
  vec3 whiteHot  = vec3(1.85, 1.30, 0.62); // HDR radiant core

  vec3 col = mix(deepAmber, warmGold, n1 * 0.6 + 0.4);
  col += vec3(0.95, 0.52, 0.16) * concentric * warmRing * 0.48;
  col += whiteHot * sunCore * 1.05;

  // Signature celestial ice-cyan halo ring around inner sun aperture (trailer 00:02 & 01:02)
  float innerCyan = smoothstep(0.34, 0.24, r) * smoothstep(0.14, 0.23, r);
  col += vec3(0.38, 0.78, 1.15) * innerCyan * (0.55 + 0.35 * n2);

  float alpha = smoothstep(1.0, 0.38, r) * (0.68 + 0.32 * sunCore);
  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.95));
}
`,Ie=`
uniform float uTime;
uniform vec3 uColorA;
uniform vec3 uColorB;
uniform float uOpacity;
uniform float uSeed;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 3; i++) {
    v += a * noise2(p);
    p = p * 2.05 + vec2(9.2, 13.7);
    a *= 0.5;
  }
  return v;
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float radial = smoothstep(1.0, 0.16, length(p * vec2(0.95, 1.15)));
  vec2 uvDrift = vUv * vec2(2.6, 2.0) + vec2(uTime * 0.022 + uSeed, -uTime * 0.008);
  float n = fbm(uvDrift);
  float shape = smoothstep(0.28, 0.74, n) * radial;
  if (shape < 0.01) discard;

  vec3 col = mix(uColorA, uColorB, smoothstep(0.22, 0.85, vUv.y + n * 0.25));
  gl_FragColor = vec4(col, shape * uOpacity);
}
`,Pe=`
uniform float uTime;
uniform vec3 uColor;
uniform float uOpacity;
uniform float uMode; // 0.0 = radial halo, 1.0 = vertical anchor beam
varying vec2 vUv;

void main() {
  if (uMode < 0.5) {
    vec2 p = vUv * 2.0 - 1.0;
    float r = length(p);
    float glow = exp(-r * r * 3.8) * smoothstep(1.0, 0.25, r);
    float pulse = 0.92 + 0.08 * sin(uTime * 1.5);
    gl_FragColor = vec4(uColor * glow * pulse, glow * uOpacity);
  } else {
    float xDist = abs(vUv.x - 0.5) * 2.0;
    float core = exp(-xDist * xDist * 18.0);
    float soft = exp(-xDist * xDist * 3.5) * 0.30;
    float yFade = smoothstep(0.0, 0.25, vUv.y) * smoothstep(1.0, 0.84, vUv.y);
    float shimmer = 0.86 + 0.14 * sin(vUv.y * 18.0 + uTime * 3.2);
    float intensity = (core + soft) * yFade * shimmer;
    gl_FragColor = vec4(uColor * intensity, intensity * uOpacity);
  }
}
`;function Me(s,e,o,r=1){return new at({color:s,emissive:e,emissiveIntensity:o,metalness:.74,roughness:.34,transparent:r<1,opacity:r,fog:!1,side:k})}function zt(s){const e=new ue;e.name="FX_WestEmeraldPortal",e.position.set(-240,125,-340),e.lookAt(0,14,40);const o=[],r=Me(2054490,865848,.38,.94),a=Me(2782836,1467486,.52,.9),t=Me(4106396,2541744,.78,.96),n=new de({color:new W(.28,1.15,.98),transparent:!0,opacity:.85,fog:!1,side:k});s.push(r,a,t,n);const h=new he(68,6.4,16,64),f=new z(h,r);e.add(f),s.push(h);const w=[{r:56,tube:4.6,z:-6,mat:a},{r:44,tube:3.6,z:-13,mat:a},{r:34,tube:2.5,z:-19,mat:t}];for(const S of w){const U=new he(S.r,S.tube,14,56),c=new z(U,S.mat);c.position.z=S.z,e.add(c),s.push(U)}const m=new ot(35,67,22,48,1,!0);m.rotateX(Math.PI*.5);const C=new de({color:1395790,transparent:!0,opacity:.34,side:k,depthWrite:!1,fog:!1}),D=new z(m,C);D.position.z=-10,e.add(D),s.push(m,C);const p=[{r:62,tube:1.5,arc:Math.PI*.42,count:3,z:3.5,speed:.14},{r:49,tube:1.3,arc:Math.PI*.52,count:2,z:-2.5,speed:-.22},{r:38,tube:1.1,arc:Math.PI*.36,count:4,z:-9.5,speed:.31}];for(const S of p){const U=new ue;U.position.z=S.z;const c=new he(S.r,S.tube,10,28,S.arc);s.push(c);for(let y=0;y<S.count;y++){const T=new z(c,y%2===0?n:t);T.rotation.z=y/S.count*Math.PI*2,U.add(T)}e.add(U),o.push({obj:U,speed:S.speed})}const i={uTime:{value:0}},v=new Ge(37,48),l=new E({name:"EmeraldPortalVortex",vertexShader:ce,fragmentShader:Pt,uniforms:i,transparent:!0,depthWrite:!1,fog:!1,side:k}),u=new z(v,l);u.position.z=-18,e.add(u),s.push(v,l);const d={uTime:{value:0},uColor:{value:new W(.05,.34,.3)},uOpacity:{value:.42},uMode:{value:0}},b=new fe(215,215),A=new E({vertexShader:ce,fragmentShader:Pe,uniforms:d,transparent:!0,blending:ae,depthWrite:!1,fog:!1}),$=new z(b,A);$.position.z=-24,e.add($),s.push(b,A);const Q={uTime:{value:0},uColor:{value:new W(.28,1.05,.9)},uOpacity:{value:.58},uMode:{value:1}},J=new fe(22,175),j=new E({vertexShader:ce,fragmentShader:Pe,uniforms:Q,transparent:!0,blending:ae,depthWrite:!1,fog:!1,side:k}),ee=new z(J,j);ee.position.set(0,-125,-4),e.add(ee),s.push(J,j);const te=[],Z=new fe(155,76);s.push(Z);const K=[{pos:[-22,-46,12],scale:1.05,op:.72,seed:1.1},{pos:[20,-50,14],scale:1,op:.68,seed:3.7},{pos:[0,-40,17],scale:1.18,op:.78,seed:6.4},{pos:[-42,-56,8],scale:.85,op:.55,seed:9.2},{pos:[42,-54,9],scale:.88,op:.55,seed:12.5}];for(const S of K){const U={uTime:{value:0},uColorA:{value:new W(.032,.088,.092)},uColorB:{value:new W(.145,.29,.27)},uOpacity:{value:S.op},uSeed:{value:S.seed}},c=new E({vertexShader:ce,fragmentShader:Ie,uniforms:U,transparent:!0,depthWrite:!1,fog:!1,side:k}),y=new z(Z,c);y.position.set(S.pos[0],S.pos[1],S.pos[2]),y.scale.setScalar(S.scale),y.renderOrder=3,e.add(y),te.push(U),s.push(c)}return{group:e,animatedRings:o,uniformsList:[i,d,Q,...te]}}function At(s){const e=new ue;e.name="FX_EastGoldenPortal",e.position.set(240,130,-340),e.lookAt(0,14,40);const o=[],r=Me(13145432,7027218,.42,.96),a=Me(14724454,10245142,.58,.94),t=new de({color:new W(1.05,.64,.24),transparent:!0,opacity:.92,fog:!1,side:k}),n=new de({color:new W(.65,1.25,1.75),fog:!1});s.push(r,a,t,n);const h=new he(75,6,16,72),f=new z(h,r);e.add(f),s.push(h);const w=[{r:58,tube:4.2,z:-5,mat:a},{r:44,tube:3,z:-11,mat:t},{r:30,tube:2,z:-16,mat:t}];for(const c of w){const y=new he(c.r,c.tube,14,60),T=new z(y,c.mat);T.position.z=c.z,e.add(T),s.push(y)}const m=new be(58,13.5,4.8),C=new be(36,7.2,3.6);s.push(m,C);for(const c of[-1,1]){const y=new z(m,r);y.position.set(c*102,-3,-6);const T=new z(C,a);T.position.set(c*134,-3,-6),e.add(y,T)}const D=new be(2.8,11.5,2.2),p=new be(1.4,4.6,1.6);s.push(D,p);for(let c=0;c<4;c++){const y=c*(Math.PI*.5),T=new z(D,n);T.position.set(Math.cos(y)*75,Math.sin(y)*75,5.5),T.rotation.z=y-Math.PI*.5,e.add(T)}const i=new ue;i.position.z=4.2;for(let c=0;c<24;c++){if(c%6===0)continue;const y=c/24*Math.PI*2,T=new z(p,c%3===0?n:t);T.position.set(Math.cos(y)*66.5,Math.sin(y)*66.5,0),T.rotation.z=y-Math.PI*.5,i.add(T)}e.add(i),o.push({obj:i,speed:-.06});const v=[{r:85,tube:1.6,arc:Math.PI*.28,count:4,z:3,speed:.1},{r:51,tube:1.5,arc:Math.PI*.45,count:3,z:-2,speed:-.17},{r:37,tube:1.2,arc:Math.PI*.35,count:3,z:-9,speed:.25}];for(const c of v){const y=new ue;y.position.z=c.z;const T=new he(c.r,c.tube,10,28,c.arc);s.push(T);for(let g=0;g<c.count;g++){const P=new z(T,g%2===0?t:a);P.rotation.z=g/c.count*Math.PI*2,y.add(P)}e.add(y),o.push({obj:y,speed:c.speed})}const l={uTime:{value:0}},u=new Ge(42,48),d=new E({name:"GoldenPortalSunCore",vertexShader:ce,fragmentShader:_t,uniforms:l,transparent:!0,depthWrite:!1,fog:!1,side:k}),b=new z(u,d);b.position.z=-15,e.add(b),s.push(u,d);const A={uTime:{value:0},uColor:{value:new W(.55,.24,.07)},uOpacity:{value:.45},uMode:{value:0}},$=new fe(260,260),Q=new E({vertexShader:ce,fragmentShader:Pe,uniforms:A,transparent:!0,blending:ae,depthWrite:!1,fog:!1}),J=new z($,Q);J.position.z=-24,e.add(J),s.push($,Q);const j={uTime:{value:0},uColor:{value:new W(.95,.56,.22)},uOpacity:{value:.5},uMode:{value:1}},ee=new fe(20,175),te=new E({vertexShader:ce,fragmentShader:Pe,uniforms:j,transparent:!0,blending:ae,depthWrite:!1,fog:!1,side:k}),Z=new z(ee,te);Z.position.set(0,-126,-5),e.add(Z),s.push(ee,te);const K=[],S=new fe(142,62);s.push(S);const U=[{pos:[76,18,10],scale:.95,op:.65,seed:2.3},{pos:[-55,-52,8],scale:1.05,op:.52,seed:5.8},{pos:[28,-60,9],scale:1.15,op:.58,seed:8.1}];for(const c of U){const y={uTime:{value:0},uColorA:{value:new W(.28,.088,.048)},uColorB:{value:new W(.75,.38,.14)},uOpacity:{value:c.op},uSeed:{value:c.seed}},T=new E({vertexShader:ce,fragmentShader:Ie,uniforms:y,transparent:!0,depthWrite:!1,fog:!1,side:k}),g=new z(S,T);g.position.set(c.pos[0],c.pos[1],c.pos[2]),g.scale.setScalar(c.scale),g.renderOrder=3,e.add(g),K.push(y),s.push(T)}return{group:e,animatedRings:o,uniformsList:[l,A,j,...K]}}function Rt(s){const e=[],o=new ue;o.name="FX_CelestialPortals";const r=zt(e),a=At(e);o.add(r.group),o.add(a.group),s.add(o);const t=[...r.animatedRings,...a.animatedRings],n=[...r.uniformsList,...a.uniformsList];return{root:o,emeraldPortal:r.group,goldenPortal:a.group,update(h,f){for(let w=0;w<t.length;w++)t[w].obj.rotation.z+=t[w].speed*h;for(let w=0;w<n.length;w++)n[w].uTime.value=f},dispose(){for(let h=0;h<e.length;h++)e[h].dispose();s.remove(o)}}}const me=`
varying vec3 vWorldPos;
varying vec3 vWorldNormal;
varying vec2 vUv;

void main() {
  vUv = uv;
  vec4 worldPos = modelMatrix * vec4(position, 1.0);
  vWorldPos = worldPos.xyz;
  vWorldNormal = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`,Ft=`
uniform float uTime;
uniform float uMinY;
uniform float uMaxY;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;
varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  float span = max(uMaxY - uMinY, 0.5);
  float h = clamp((vWorldPos.y - uMinY) / span, 0.0, 1.0);

  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float ndotv = abs(dot(N, V));
  float viewFade = smoothstep(0.05, 0.40, ndotv);

  // Soft side taper when mesh has UVs (prevents hard rectangular billboard edges)
  float sideTaper = smoothstep(0.0, 0.14, vUv.x) * smoothstep(1.0, 0.86, vUv.x);
  // If mesh had no UVs (vUv.x == 0 everywhere), keep sideTaper at 1.0
  sideTaper = mix(1.0, sideTaper, step(0.001, vUv.x + vUv.y));

  float horiz = vWorldPos.x * 0.42 + vWorldPos.z * 0.42;

  // Crisp rising vertical light rays & streaks
  float streak1 = noise2(vec2(horiz * 2.4, h * 2.4 - uTime * 0.55));
  float streak2 = noise2(vec2(horiz * 6.2 + 4.1, h * 4.0 - uTime * 1.15));
  float fineRays = pow(0.5 + 0.5 * sin(horiz * 8.0 + streak1 * 2.5), 3.0);
  float rays = clamp(streak1 * 0.48 + streak2 * 0.42 + fineRays * 0.55, 0.0, 1.5);

  // Crystalline pixel/diamond shimmer near base contour (trailer 00:53)
  vec2 cell = floor(vec2(horiz * 4.8, h * 18.0 - uTime * 1.4));
  float sparkle = step(0.84, hash21(cell)) * smoothstep(0.48, 0.03, h);

  float baseBlaze = exp(-h * 7.5);
  float verticalFade = smoothstep(1.0, 0.10, h) * smoothstep(0.0, 0.03, h);
  float pulse = 0.90 + 0.10 * sin(uTime * 2.6 + horiz * 0.5);

  // Rich linear fiery amber-gold (#ff9c28 -> #fff0b0) so Citadel crown blazes without clipping white
  vec3 coreWhite = vec3(1.95, 1.32, 0.36);
  vec3 warmGold  = vec3(1.28, 0.46, 0.045);
  vec3 softAmber = vec3(0.72, 0.20, 0.025);

  vec3 col = mix(warmGold, softAmber, smoothstep(0.12, 0.90, h));
  col *= (0.48 + 0.82 * rays);
  col += coreWhite * (baseBlaze * 0.86 + sparkle * 0.62);

  float alpha = (verticalFade * (0.24 + 0.48 * rays) + baseBlaze * 0.58 + sparkle * 0.28)
              * mix(0.45, 1.0, viewFade) * sideTaper;

  gl_FragColor = vec4(col * pulse, clamp(alpha, 0.0, 0.92));
}
`,Et=`
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float ridge(vec2 p) {
  return 1.0 - abs(noise2(p) * 2.0 - 1.0);
}

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.0);

  vec2 p = vec2(vWorldPos.x * 0.65 + vWorldPos.z * 0.65, vWorldPos.y * 0.9 + vWorldPos.z * 0.35);

  float warp = noise2(p * 1.15 + vec2(uTime * 0.35, -uTime * 0.55));
  float vein1 = pow(ridge(p * 1.85 + vec2(warp * 1.6, -uTime * 0.85)), 6.0);
  float vein2 = pow(ridge(p * 3.80 - vec2(warp * 1.2, uTime * 1.35)), 7.0);
  float plasma = noise2(p * 1.4 - vec2(0.0, uTime * 0.45));
  float crackle = clamp(vein1 * 1.2 + vein2 * 0.95, 0.0, 1.5);

  float pulse = 0.88 + 0.12 * sin(uTime * 4.5 + p.x * 1.4 + p.y * 2.1);

  // Rich dark dimensional void + electric saturated violet + razor-bright magenta-white lightning veins
  vec3 voidIndigo = vec3(0.032, 0.005, 0.085);
  vec3 violetGlow = vec3(0.48, 0.055, 0.98);
  vec3 hotMagenta = vec3(1.85, 0.58, 2.25);

  vec3 col = mix(voidIndigo, violetGlow, plasma * 0.65 + fresnel * 0.5);
  col += hotMagenta * crackle * 0.95;
  col += violetGlow * fresnel * 0.55;

  float alpha = clamp(0.55 + plasma * 0.22 + crackle * 0.45 + fresnel * 0.3, 0.0, 0.95);
  gl_FragColor = vec4(col * pulse, alpha);
}
`,Bt=`
uniform float uTime;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 1.8);

  vec2 p = vec2(vWorldPos.x * 0.65 + vWorldPos.z * 0.65, vWorldPos.y * 0.85 + vWorldPos.x * 0.3);
  float flow = noise2(p * 2.2 - vec2(uTime * 0.5, uTime * 0.7));
  float ridge = pow(1.0 - abs(noise2(p * 3.8 + vec2(flow * 1.4, -uTime * 0.6)) * 2.0 - 1.0), 5.0);
  float wave = 0.84 + 0.16 * sin(uTime * 3.1 - (vWorldPos.x + vWorldPos.z) * 0.35);

  vec3 deepAmber  = vec3(0.42, 0.11, 0.012);
  vec3 moltenGold = vec3(1.08, 0.50, 0.06);
  vec3 whiteHot   = vec3(2.15, 1.55, 0.55);

  vec3 col = mix(deepAmber, moltenGold, flow * 0.72 + 0.28);
  col += whiteHot * (ridge * 0.90 + fresnel * 0.25);

  gl_FragColor = vec4(col * wave, 0.95);
}
`,Wt=`
uniform float uTime;
uniform vec3 uWorldCenter;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

float noise2(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

void main() {
  vec3 rel = normalize(vWorldPos - uWorldCenter);
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.2);

  float lon = atan(rel.x, rel.z) + uTime * 0.42;
  float lat = asin(clamp(rel.y, -1.0, 1.0));

  float lonLines = smoothstep(0.92, 0.985, abs(cos(lon * 6.0)));
  float latLines = smoothstep(0.93, 0.985, abs(cos(lat * 6.0)));
  float grid = max(lonLines, latLines);

  float land = smoothstep(0.50, 0.65, noise2(vec2(lon * 2.2, lat * 3.1)));
  float scan = 0.72 + 0.28 * sin(rel.y * 55.0 - uTime * 5.0);
  float sweep = exp(-abs(rel.y - sin(uTime * 0.9) * 0.85) * 16.0);

  // Rich true-linear cyan so grid lines & continents stay razor-crisp!
  vec3 deepCyan  = vec3(0.012, 0.14, 0.24);
  vec3 holoCyan  = vec3(0.08, 0.82, 1.18);
  vec3 brightRim = vec3(0.45, 1.45, 1.75);

  vec3 col = deepCyan * (0.45 + 0.55 * land);
  col += holoCyan * (grid * 0.90 + land * 0.35);
  col += brightRim * (fresnel * 0.85 + sweep * 0.65);
  col *= scan;

  float alpha = clamp(0.32 + grid * 0.45 + land * 0.20 + fresnel * 0.55 + sweep * 0.28, 0.0, 0.92);
  gl_FragColor = vec4(col, alpha);
}
`,Dt=`
uniform float uTime;
uniform float uMinY;
uniform float uMaxY;

varying vec3 vWorldPos;
varying vec3 vWorldNormal;

float hash21(vec2 p) {
  p = fract(p * vec2(127.1, 311.7));
  p += dot(p, p + 34.5);
  return fract(p.x * p.y);
}

void main() {
  float span = max(uMaxY - uMinY, 0.5);
  float h = clamp((vWorldPos.y - uMinY) / span, 0.0, 1.0);

  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float fresnel = pow(1.0 - abs(dot(N, V)), 2.2);

  float angle = atan(vWorldNormal.x, vWorldNormal.z);
  float helix = pow(0.5 + 0.5 * sin(angle * 3.0 + h * 14.0 - uTime * 2.2), 5.0);

  vec2 bubbleGrid = vec2(angle * 5.0, h * 12.0 - uTime * 0.85);
  vec2 cell = floor(bubbleGrid);
  vec2 fracCell = fract(bubbleGrid) - 0.5;
  float rnd = hash21(cell);
  float bubble = step(0.72, rnd) * smoothstep(0.24, 0.05, length(fracCell));

  float rimBands = exp(-h * 11.0) + exp(-(1.0 - h) * 11.0);

  vec3 aquaTint = vec3(0.032, 0.26, 0.34);
  vec3 cyanGlow = vec3(0.16, 1.05, 1.25);

  vec3 col = aquaTint * 0.65 + cyanGlow * (fresnel * 0.85 + helix * 0.26 + bubble * 0.72 + rimBands * 0.55);
  float alpha = clamp(0.14 + fresnel * 0.44 + helix * 0.12 + bubble * 0.34 + rimBands * 0.32, 0.0, 0.78);
  gl_FragColor = vec4(col, alpha);
}
`,Gt=`
uniform float uTime;
uniform vec3 uWorldCenter;
uniform float uRadius;

varying vec3 vWorldPos;

void main() {
  vec2 delta = (vWorldPos.xz - uWorldCenter.xz) / max(uRadius, 0.5);
  float r = length(delta);
  float angle = atan(delta.y, delta.x);

  float spiral1 = 0.5 + 0.5 * sin(angle * 4.0 - r * 11.0 + uTime * 3.8);
  float spiral2 = 0.5 + 0.5 * sin(angle * 6.0 + r * 7.5 - uTime * 2.4);
  float rings = 0.5 + 0.5 * sin(r * 16.0 - uTime * 4.5);

  float outerRing = smoothstep(1.02, 0.86, r) * smoothstep(0.68, 0.84, r);
  float innerEye  = exp(-r * r * 9.0);
  float discMask  = smoothstep(1.04, 0.88, r);

  vec3 deepPurple = vec3(0.10, 0.015, 0.28);
  vec3 neonViolet = vec3(0.75, 0.12, 1.48);
  vec3 starGold   = vec3(1.85, 1.18, 0.28);

  vec3 col = mix(deepPurple, neonViolet, spiral1 * 0.65 + rings * 0.35);
  col += starGold * (innerEye * 1.15 + outerRing * spiral2 * 0.75);
  col += neonViolet * outerRing * 0.85;

  float pulse = 0.88 + 0.12 * sin(uTime * 4.2);
  float alpha = discMask * clamp(0.62 + outerRing * 0.38 + innerEye * 0.40 + spiral1 * 0.22, 0.0, 0.96);
  gl_FragColor = vec4(col * pulse, alpha);
}
`,Ut=`
varying vec2 vUv;
varying vec3 vWorldPos;
varying vec3 vWorldNormal;

void main() {
  vUv = uv;
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorldPos = wp.xyz;
  vWorldNormal = normalize(mat3(modelMatrix) * normal);
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`,kt=`
uniform float uTime;
uniform vec3 uColorBase;
uniform vec3 uColorTop;
uniform float uIntensity;
uniform float uSeed;

varying vec2 vUv;
varying vec3 vWorldPos;
varying vec3 vWorldNormal;

void main() {
  vec3 V = normalize(cameraPosition - vWorldPos);
  vec3 N = normalize(vWorldNormal);
  float edgeFade = pow(abs(dot(N, V)), 0.85);

  float xEdge = smoothstep(0.0, 0.30, vUv.x) * smoothstep(1.0, 0.70, vUv.x);
  float yFade = smoothstep(0.0, 0.14, vUv.y) * smoothstep(1.0, 0.08, vUv.y);

  float s1 = 0.5 + 0.5 * sin(vUv.x * 18.0 + uSeed + uTime * 0.4);
  float s2 = 0.5 + 0.5 * sin(vUv.x * 34.0 - uSeed * 2.1 - uTime * 0.75);
  float upWave = 0.82 + 0.18 * sin(vUv.y * 8.0 - uTime * 1.4 + uSeed);
  float streaks = 0.50 + 0.34 * s1 + 0.24 * s2;

  vec3 col = mix(uColorBase, uColorTop, smoothstep(0.0, 0.85, vUv.y));
  float alpha = xEdge * yFade * edgeFade * streaks * upWave * uIntensity;
  if (alpha < 0.002) discard;

  gl_FragColor = vec4(col * alpha, alpha);
}
`;function Nt(s,e,o){const r=new ue;r.name="FX_VolumetricGodRays";const a=({pos:h,width:f,height:w,rotY:m,tiltZ:C,colorBase:D,colorTop:p,intensity:i,seed:v})=>{const l={uTime:{value:0},uColorBase:{value:new W(...D)},uColorTop:{value:new W(...p)},uIntensity:{value:i},uSeed:{value:v}},u=new fe(f,w),d=new E({vertexShader:Ut,fragmentShader:kt,uniforms:l,transparent:!0,blending:ae,depthWrite:!1,side:k}),b=new z(u,d);b.position.set(h[0],h[1],h[2]),b.rotation.y=m,b.rotation.z=C,b.renderOrder=6,r.add(b),e.push(u,d),o.push(l)},t=[{pos:[0,64,-44],width:28,height:64,rotY:0,tiltZ:0,colorBase:[1.22,.5,.07],colorTop:[.62,.18,.03],intensity:.23,seed:.4},{pos:[0,64,-44],width:28,height:64,rotY:1.05,tiltZ:.02,colorBase:[1.22,.5,.07],colorTop:[.62,.18,.03],intensity:.21,seed:2.1},{pos:[0,64,-44],width:26,height:64,rotY:2.1,tiltZ:-.02,colorBase:[1.14,.45,.06],colorTop:[.56,.16,.03],intensity:.2,seed:4.3},{pos:[5,58,-41],width:16,height:52,rotY:.52,tiltZ:-.04,colorBase:[1.35,.62,.1],colorTop:[.68,.22,.04],intensity:.2,seed:6.7},{pos:[-5,56,-42],width:16,height:50,rotY:-.52,tiltZ:.04,colorBase:[1.1,.42,.08],colorTop:[.5,.12,.44],intensity:.19,seed:8.9},{pos:[-14,38,-42],width:15,height:34,rotY:.35,tiltZ:.06,colorBase:[.62,.12,1.15],colorTop:[.22,.05,.52],intensity:.22,seed:11.2}],n=[{pos:[74,38,-18],width:26,height:42,rotY:.2,tiltZ:-.03,colorBase:[1.1,.56,.12],colorTop:[.55,.22,.05],intensity:.22,seed:14.1},{pos:[74,38,-18],width:26,height:42,rotY:1.77,tiltZ:.03,colorBase:[1.1,.56,.12],colorTop:[.55,.22,.05],intensity:.2,seed:16.8},{pos:[72,34,-16],width:16,height:34,rotY:.95,tiltZ:-.05,colorBase:[1.28,.72,.18],colorTop:[.62,.28,.07],intensity:.2,seed:19.4}];for(const h of t)a(h);for(const h of n)a(h);return s.add(r),r}function It(s){const e=[],o=[],r=[],a=[],t=new WeakSet,n=new st,h=new X,f=new X,w=Nt(s,a,e);function m(p){if(!p.geometry)return;p.geometry.computeBoundingBox();const i=p.geometry.boundingBox;if(i){const l=new X;i.getCenter(l),l.lengthSq()>.09&&(p.geometry=p.geometry.clone(),p.geometry.translate(-l.x,-l.y,-l.z),p.position.add(l),a.push(p.geometry))}const v=Math.abs(Math.sin(p.position.x*12.9898+p.position.y*78.233+p.position.z*37.719)*43758.5453)%1;o.push({mesh:p,baseY:p.position.y,baseRotX:p.rotation.x,baseRotY:p.rotation.y,baseRotZ:p.rotation.z,amp:.28+v*.36,speed:.75+v*.65,phase:v*Math.PI*2,tiltAmp:.05+v*.07})}function C(p,i,v){const l=new de({color:new W(.18,1.05,1.45),transparent:!0,opacity:.72,blending:ae,depthWrite:!1}),u=new he(v*1.28,Math.max(.03,v*.02),8,48),d=new he(v*1.46,Math.max(.025,v*.015),8,48),b=new z(u,l),A=new z(d,l);b.position.copy(i),A.position.copy(i),b.rotation.set(Math.PI*.35,.2,0),A.rotation.set(-Math.PI*.28,0,.4),p.add(b,A),r.push({mesh:b,speedX:.18,speedY:.55,speedZ:.12},{mesh:A,speedX:-.22,speedY:-.38,speedZ:.25}),a.push(l,u,d)}function D(p){p&&(p.updateMatrixWorld(!0),p.traverse(i=>{if(!i.isMesh||t.has(i))return;const l=(i.name||"").toUpperCase();if(l.startsWith("COL_ONLY_")){i.visible=!1,i.castShadow=!1,i.receiveShadow=!1;return}if(l.startsWith("FX_ENERGYCURTAIN")){t.add(i),n.setFromObject(i);const u={uTime:{value:0},uMinY:{value:isFinite(n.min.y)?n.min.y:0},uMaxY:{value:isFinite(n.max.y)?n.max.y:20}},d=new E({name:"FX_EnergyCurtainMat",vertexShader:me,fragmentShader:Ft,uniforms:u,transparent:!0,blending:ae,depthWrite:!1,side:k});i.material=d,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=5,e.push(u),a.push(d);return}if(l.startsWith("FX_VIOLETRIFT")){t.add(i);const u={uTime:{value:0}},d=new E({name:"FX_VioletRiftMat",vertexShader:me,fragmentShader:Et,uniforms:u,transparent:!0,depthWrite:!1,side:k});i.material=d,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=4,e.push(u),a.push(d);return}if(l.startsWith("FX_GOLDENCRACK")){t.add(i);const u={uTime:{value:0}},d=new E({name:"FX_GoldenCrackMat",vertexShader:me,fragmentShader:Bt,uniforms:u,transparent:!0,side:k});i.material=d,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=3,e.push(u),a.push(d);return}if(l.startsWith("FX_HOLOGLOBE")){t.add(i),n.setFromObject(i),n.getCenter(h),n.getSize(f);const u=Math.max(f.x,f.y,f.z)*.5||1.8;i.geometry.computeBoundingBox();const d=new X;i.geometry.boundingBox&&i.geometry.boundingBox.getCenter(d);const b={uTime:{value:0},uWorldCenter:{value:h.clone()}},A=new E({name:"FX_HoloGlobeMat",vertexShader:me,fragmentShader:Wt,uniforms:b,transparent:!0,blending:ae,depthWrite:!1,side:k});i.material=A,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=5,e.push(b),a.push(A),C(i,d,u);return}if(l.startsWith("FX_BIOPOD")){t.add(i),n.setFromObject(i);const u={uTime:{value:0},uMinY:{value:isFinite(n.min.y)?n.min.y:0},uMaxY:{value:isFinite(n.max.y)?n.max.y:4}},d=new E({name:"FX_BioPodMat",vertexShader:me,fragmentShader:Dt,uniforms:u,transparent:!0,depthWrite:!1,side:k});i.material=d,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=4,e.push(u),a.push(d);return}if(l.startsWith("FX_FLOATINGSHARD")){t.add(i),m(i),i.castShadow=!0,i.receiveShadow=!0;return}if(l.startsWith("FX_WARPPAD")){t.add(i),n.setFromObject(i),n.getCenter(h),n.getSize(f);const u=Math.max(f.x,f.z)*.5||1.6,d={uTime:{value:0},uWorldCenter:{value:h.clone()},uRadius:{value:u}},b=new E({name:"FX_WarpPadMat",vertexShader:me,fragmentShader:Gt,uniforms:d,transparent:!0,depthWrite:!1,side:k});i.material=b,i.castShadow=!1,i.receiveShadow=!1,i.renderOrder=4,e.push(d),a.push(b);return}!l.startsWith("VIS_SKYLINE")&&!l.startsWith("FX_")?(i.castShadow=!0,i.receiveShadow=!0):l.startsWith("VIS_SKYLINE")&&(i.castShadow=!1,i.receiveShadow=!1)}))}return{enhanceLoadedScene:D,update(p,i){for(let v=0;v<e.length;v++)e[v].uTime.value=i;for(let v=0;v<o.length;v++){const l=o[v],u=i*l.speed+l.phase;l.mesh.position.y=l.baseY+Math.sin(u)*l.amp,l.mesh.rotation.x=l.baseRotX+Math.sin(u*.72)*l.tiltAmp,l.mesh.rotation.z=l.baseRotZ+Math.cos(u*.58)*l.tiltAmp,l.mesh.rotation.y=l.baseRotY+Math.sin(u*.35)*(l.tiltAmp*1.4)}for(let v=0;v<r.length;v++){const l=r[v];l.mesh.rotation.x+=l.speedX*p,l.mesh.rotation.y+=l.speedY*p,l.mesh.rotation.z+=l.speedZ*p}},dispose(){for(let p=0;p<a.length;p++)a[p].dispose();s.remove(w)}}}const Ot=`
uniform float uTime;
uniform float uPixelRatio;

attribute vec3 aColor;
attribute float aSize;
attribute vec3 aMotion; // x = riseSpeed, y = phase, z = swayAmp

varying vec3 vColor;
varying float vAlpha;

void main() {
  vec3 pos = position;
  float rise = aMotion.x;
  float phase = aMotion.y;
  float sway = aMotion.z;

  // Wrap vertical ascending drift cleanly between Y = 0.5 and Y = 48.5
  float ySpan = 48.0;
  float yWrapped = mod(pos.y + uTime * rise, ySpan) + 0.5;
  pos.y = yWrapped;
  pos.x += sin(uTime * 0.65 + phase + yWrapped * 0.14) * sway;
  pos.z += cos(uTime * 0.55 + phase * 1.3 + yWrapped * 0.12) * sway;

  // Smooth fade in at bottom & out at top + gentle twinkle
  float edgeFade = smoothstep(0.5, 4.5, yWrapped) * smoothstep(48.5, 38.0, yWrapped);
  float twinkle = 0.65 + 0.35 * sin(uTime * 2.4 + phase * 5.0);

  vec4 mvPos = modelViewMatrix * vec4(pos, 1.0);
  float dist = max(-mvPos.z, 1.0);

  vColor = aColor;
  vAlpha = edgeFade * twinkle * smoothstep(185.0, 40.0, dist);

  gl_PointSize = clamp((aSize * 210.0 * uPixelRatio) / dist, 1.5, 22.0);
  gl_Position = projectionMatrix * mvPos;
}
`,Lt=`
varying vec3 vColor;
varying float vAlpha;

void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(p, p);
  if (r2 > 1.0) discard;

  float core = exp(-r2 * 4.5);
  float halo = (1.0 - r2) * 0.45;
  float intensity = core + halo;

  gl_FragColor = vec4(vColor * intensity, intensity * vAlpha);
}
`,Vt=`
uniform float uPixelRatio;

attribute vec3 aColor;
attribute float aSize;
attribute float aAlpha;
attribute float aType;

varying vec3 vColor;
varying float vAlpha;
varying float vType;

void main() {
  vColor = aColor;
  vAlpha = aAlpha;
  vType = aType;

  if (aAlpha <= 0.004) {
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    gl_PointSize = 0.0;
    return;
  }

  vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
  float dist = max(-mvPos.z, 0.8);
  gl_PointSize = clamp((aSize * 260.0 * uPixelRatio) / dist, 1.5, 68.0);
  gl_Position = projectionMatrix * mvPos;
}
`,Yt=`
varying vec3 vColor;
varying float vAlpha;
varying float vType;

void main() {
  if (vAlpha <= 0.004) discard;
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(p, p);
  if (r2 > 1.0) discard;

  float shape = 0.0;
  if (vType < 0.5) {
    // Type 0: Sharp bright spark / boost streak
    float core = exp(-r2 * 7.5);
    float flare = exp(-abs(p.x) * 6.0) * exp(-abs(p.y) * 2.6) * 0.55;
    shape = core + flare;
  } else if (vType < 1.5) {
    // Type 1: Swirling Nightcrawler BAMF puff
    float r = sqrt(r2);
    float ring = smoothstep(1.0, 0.25, r) * (0.65 + 0.35 * sin(atan(p.y, p.x) * 3.0 + r * 4.0));
    shape = ring * 0.72;
  } else {
    // Type 2: Blazing 4-point star flash
    float crossX = exp(-abs(p.x) * 9.0) * exp(-abs(p.y) * 2.2);
    float crossY = exp(-abs(p.y) * 9.0) * exp(-abs(p.x) * 2.2);
    float center = exp(-r2 * 8.0);
    shape = clamp(center + (crossX + crossY) * 0.85, 0.0, 1.6);
  }

  gl_FragColor = vec4(vColor * shape, clamp(shape * vAlpha, 0.0, 1.0));
}
`,V=1400,_e=6;function Ht(s,e){const t=new Float32Array(1920),n=new Float32Array(640*3),h=new Float32Array(640),f=new Float32Array(640*3);let w=1337;const m=()=>(w=w*16807%2147483647,(w-1)/2147483646);for(let v=0;v<340;v++){const l=v*3;v<120?(t[l]=(m()-.5)*42,t[l+1]=m()*48,t[l+2]=-44+(m()-.5)*38):(t[l]=-14+m()*124,t[l+1]=m()*48,t[l+2]=(m()-.5)*185);const d=m();n[l]=1.65+d*.65,n[l+1]=.95+d*.65,n[l+2]=.28+d*.35,h[v]=.22+m()*.34,f[l]=.9+m()*1.6,f[l+1]=m()*Math.PI*2,f[l+2]=.5+m()*1.2}for(let v=0;v<300;v++){const l=340+v,u=l*3;v<100?(t[u]=-82+(m()-.5)*52,t[u+1]=m()*44,t[u+2]=-18+(m()-.5)*62):(t[u]=-112+m()*126,t[u+1]=m()*44,t[u+2]=(m()-.5)*185),m()>.68?(n[u]=.35,n[u+1]=1.48,n[u+2]=1.38):(n[u]=1.35+m()*.55,n[u+1]=.35+m()*.25,n[u+2]=2.05+m()*.35),h[l]=.24+m()*.38,f[u]=.55+m()*1.1,f[u+1]=m()*Math.PI*2,f[u+2]=.65+m()*1.35}const C=new ze;C.setAttribute("position",new ne(t,3)),C.setAttribute("aColor",new ne(n,3)),C.setAttribute("aSize",new ne(h,1)),C.setAttribute("aMotion",new ne(f,3)),C.boundingSphere=new Ue(new X(0,24,0),220);const D={uTime:{value:0},uPixelRatio:{value:Math.min(typeof window<"u"&&window.devicePixelRatio||1,2)}},p=new E({name:"FX_AmbientEmbersMat",vertexShader:Ot,fragmentShader:Lt,uniforms:D,transparent:!0,blending:ae,depthWrite:!1}),i=new ke(C,p);return i.name="FX_AmbientEmbers",i.frustumCulled=!1,i.renderOrder=7,s.add(i),e.push(C,p),{points:i,uniforms:D}}function Xt(){if(typeof document>"u")return{setIntensity(){},dispose(){}};let s=document.getElementById("sk8r-boost-speedlines");s||(s=document.createElement("div"),s.id="sk8r-boost-speedlines",s.style.cssText=["position:fixed","inset:0","pointer-events:none","z-index:4","opacity:0","transition:opacity 0.14s ease-out","background:repeating-conic-gradient(from 0deg at 50% 50%, rgba(120,245,255,0.22) 0deg 1.1deg, transparent 1.1deg 7.5deg)","mask-image:radial-gradient(ellipse 62% 58% at 50% 50%, transparent 46%, black 92%)","-webkit-mask-image:radial-gradient(ellipse 62% 58% at 50% 50%, transparent 46%, black 92%)","mix-blend-mode:screen"].join(";"),document.body.appendChild(s));let e=0,o=0;return{setIntensity(r,a,t){const n=r>e?10:6;if(e+=(r-e)*Math.min(1,a*n),e<.008){s.style.opacity!=="0"&&(s.style.opacity="0");return}if(o=(o+a*26)%360,s.style.opacity=e.toFixed(3),t!==void 0){const h=t>>16&255,f=t>>8&255,w=t&255;s.style.background=`repeating-conic-gradient(from ${o.toFixed(1)}deg at 50% 50%, rgba(${h},${f},${w},0.26) 0deg 1.2deg, transparent 1.2deg 7.5deg)`}},dispose(){s&&s.parentNode&&s.parentNode.removeChild(s)}}}function Qt(s){const e=[],o=Ht(s,e),r=Xt(),a=new Float32Array(V*3),t=new Float32Array(V*3),n=new Float32Array(V),h=new Float32Array(V),f=new Float32Array(V),w=new Float32Array(V),m=new Float32Array(V),C=new Float32Array(V),D=new Float32Array(V),p=new Float32Array(V),i=new Float32Array(V),v=new Float32Array(V),l=new Float32Array(V),u=new Float32Array(V);let d=0;const b=new ze,A=new ne(a,3),$=new ne(t,3),Q=new ne(n,1),J=new ne(h,1),j=new ne(f,1);A.setUsage(ye),$.setUsage(ye),Q.setUsage(ye),J.setUsage(ye),j.setUsage(ye),b.setAttribute("position",A),b.setAttribute("aColor",$),b.setAttribute("aSize",Q),b.setAttribute("aAlpha",J),b.setAttribute("aType",j),b.boundingSphere=new Ue(new X(0,15,0),300);const ee={uPixelRatio:{value:Math.min(typeof window<"u"&&window.devicePixelRatio||1,2)}},te=new E({name:"FX_DynamicParticlesMat",vertexShader:Vt,fragmentShader:Yt,uniforms:ee,transparent:!0,blending:ae,depthWrite:!1}),Z=new ke(b,te);Z.name="FX_DynamicParticles",Z.frustumCulled=!1,Z.renderOrder=9,s.add(Z),e.push(b,te);const K=[],S=new it(.65,1,32);S.rotateX(-Math.PI*.5),e.push(S);for(let x=0;x<_e;x++){const R=new de({color:12604927,transparent:!0,opacity:0,blending:ae,depthWrite:!1,side:k}),_=new z(S,R);_.visible=!1,_.renderOrder=8,s.add(_),e.push(R),K.push({mesh:_,mat:R,age:1,life:.4,maxScale:4.5})}let U=0;const c=new W,y=new X,T=new X,g=new X;let P=0,G=!1,N=3732223;function I(x,R,_,B,Y,O,H,se,M,F,L,re,xe,Ve,Ye=0){const q=d;d=(d+1)%V;const pe=q*3;a[pe]=x,a[pe+1]=R,a[pe+2]=_,t[pe]=H,t[pe+1]=se,t[pe+2]=M,w[q]=B,m[q]=Y,C[q]=O,D[q]=0,p[q]=L,i[q]=re,v[q]=xe,l[q]=F,u[q]=Ye,n[q]=F,h[q]=1,f[q]=Ve}function ie(x,R,_=16763972,B=12){if(!x)return;c.setHex(_!==void 0?_:16763972);const Y=R?R.x*.25:0,O=R?Math.max(R.y*.15,0):0,H=R?R.z*.25:0,se=Math.min(Math.max(B|0,1),64);for(let M=0;M<se;M++){const F=Math.random()*Math.PI*2,L=2.4+Math.random()*6.8,re=1.8+Math.random()*5.2,xe=Math.random()>.65?1.55:1.15;I(x.x+(Math.random()-.5)*.28,x.y+Math.random()*.18,x.z+(Math.random()-.5)*.28,Y+Math.cos(F)*L,O+re,H+Math.sin(F)*L,Math.min(c.r*1.9*xe+.35,2.6),Math.min(c.g*1.9*xe+.25,2.4),Math.min(c.b*1.9*xe+.15,2.4),.18+Math.random()*.22,.28+Math.random()*.34,-15,.97,0,-.18)}}function le(x,R=11816191){if(!x)return;c.setHex(R!==void 0?R:11816191);for(let B=0;B<24;B++){const Y=B/24*Math.PI*2+Math.random()*.3,O=1.6+Math.random()*4.2,H=.6+Math.random()*3.4;I(x.x+(Math.random()-.5)*.6,x.y+.4+Math.random()*.9,x.z+(Math.random()-.5)*.6,Math.cos(Y)*O,H,Math.sin(Y)*O,c.r*1.55+.2,c.g*.95+.08,c.b*1.75+.3,.75+Math.random()*.65,.48+Math.random()*.36,.8,.92,1,1.35)}for(let B=0;B<26;B++){const Y=Math.random()*Math.PI*2,O=(Math.random()-.3)*Math.PI,H=4+Math.random()*8.5,se=B%4===0,M=se?2.4:c.r*1.9+.5,F=se?1.85:c.g*1.5+.3,L=se?.65:c.b*2.1+.5;I(x.x,x.y+.75,x.z,Math.cos(Y)*Math.cos(O)*H,Math.sin(O)*H+2.2,Math.sin(Y)*Math.cos(O)*H,M,F,L,.34+Math.random()*.32,.34+Math.random()*.28,-6,.94,2,-.25)}const _=K[U];U=(U+1)%_e,_.mesh.position.set(x.x,x.y+.22,x.z),_.mesh.scale.setScalar(.35),_.mesh.visible=!0,_.mat.color.copy(c).multiplyScalar(1.6),_.mat.opacity=.95,_.age=0,_.life=.42,_.maxScale=4.6}function we(x,R,_,B=3732223){if(G=!!_,B!==void 0&&(N=B),!(!_||!x)){c.setHex(N),R?(y.set(1,0,0).applyQuaternion(R),g.set(0,1,0).applyQuaternion(R),T.set(0,0,1).applyQuaternion(R)):(y.set(1,0,0),g.set(0,1,0),T.set(0,0,1)),P+=1;for(let Y=-1;Y<=1;Y+=2){const O=Y*.34,H=x.x+y.x*O+g.x*.38+T.x*.45,se=x.y+y.y*O+g.y*.38+T.y*.45,M=x.z+y.z*O+g.z*.38+T.z*.45,F=3.2+Math.random()*2.4;I(H,se,M,T.x*F+(Math.random()-.5)*.8,T.y*F+.35+(Math.random()-.5)*.6,T.z*F+(Math.random()-.5)*.8,c.r*1.9+.3,c.g*1.9+.35,c.b*2+.4,.34+Math.random()*.18,.24+Math.random()*.14,0,.9,0,-.5)}(P&1)===0&&I(x.x+T.x*.6+(Math.random()-.5)*.45,x.y+.55+(Math.random()-.5)*.4,x.z+T.z*.6+(Math.random()-.5)*.45,T.x*5+(Math.random()-.5)*2,.8+Math.random()*1.2,T.z*5+(Math.random()-.5)*2,2.2,2.2,2.4,.26,.18,0,.92,2,-.4)}}function Oe(x,R,_){const B=Math.min(Math.max(x||.016,.001),.05);o.uniforms.uTime.value=R;const Y=G||!!(_&&_.boosting),O=_&&_.character==="aero"?16758840:N;r.setIntensity(Y?.82:0,B,O),G=!1;let H=!1;const se=Math.pow(.95,B*60);for(let M=0;M<V;M++){if(h[M]<=0)continue;H=!0,D[M]+=B;const F=D[M]/p[M];if(F>=1){h[M]=0;continue}const L=M*3;m[M]+=i[M]*B;const re=v[M]<.99?Math.pow(v[M],B*60):se;w[M]*=re,m[M]*=re,C[M]*=re,a[L]+=w[M]*B,a[L+1]+=m[M]*B,a[L+2]+=C[M]*B,f[M]<.5&&a[L+1]<.04&&m[M]<0&&(a[L+1]=.04,m[M]*=-.35),h[M]=(1-F)*(1-F*.35),n[M]=Math.max(.05,l[M]+u[M]*F)}H&&(A.needsUpdate=!0,$.needsUpdate=!0,Q.needsUpdate=!0,J.needsUpdate=!0,j.needsUpdate=!0);for(let M=0;M<_e;M++){const F=K[M];if(!F.mesh.visible)continue;F.age+=B;const L=F.age/F.life;if(L>=1){F.mesh.visible=!1;continue}const re=1-Math.pow(1-L,3);F.mesh.scale.setScalar(.35+re*F.maxScale),F.mat.opacity=(1-L)*.92}}function Le(x){const R=Math.min(x||1,2);o.uniforms.uPixelRatio.value=R,ee.uPixelRatio.value=R}return{emitSparks:ie,emitBamfBurst:le,updateBoostTrail:we,update:Oe,setPixelRatio:Le,dispose(){r.dispose();for(let x=0;x<e.length;x++)e[x].dispose();s.remove(o.points),s.remove(Z);for(let x=0;x<K.length;x++)s.remove(K[x].mesh)}}}function jt(s){try{const e=new ht(s);e.compileEquirectangularShader();const o=new ft,r=new De(20,24,16),a=new E({side:We,vertexShader:`
        varying vec3 vDir;
        void main() {
          vDir = normalize(position);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,fragmentShader:`
        varying vec3 vDir;
        void main() {
          float side = smoothstep(-0.25, 0.25, vDir.x);
          float up = smoothstep(-0.2, 0.65, vDir.y);

          vec3 westGround = vec3(0.13, 0.16, 0.22);
          vec3 westSky    = vec3(0.26, 0.36, 0.52);
          vec3 westTop    = vec3(0.28, 0.20, 0.44);
          vec3 westCol = mix(westGround, mix(westSky, westTop, smoothstep(0.3, 0.9, vDir.y)), up);

          vec3 eastGround = vec3(0.30, 0.21, 0.14);
          vec3 eastSky    = vec3(0.94, 0.62, 0.30);
          vec3 eastTop    = vec3(0.56, 0.32, 0.24);
          vec3 eastCol = mix(eastGround, mix(eastSky, eastTop, smoothstep(0.35, 0.9, vDir.y)), up);

          vec3 col = mix(westCol, eastCol, side);
          // Warm champagne-gold sun specular highlight from East-South key light
          float sun = pow(max(dot(vDir, normalize(vec3(0.65, 0.68, 0.34))), 0.0), 18.0);
          col += vec3(2.1, 1.62, 0.92) * sun;
          // Crisp sky-blue specular bounce from West-North rim light (neutralized green so gold stays warm!)
          float rim = pow(max(dot(vDir, normalize(vec3(-0.68, 0.56, -0.42))), 0.0), 12.0);
          col += vec3(0.42, 0.68, 0.98) * rim;

          gl_FragColor = vec4(col, 1.0);
        }
      `}),t=new z(r,a);o.add(t);const n=e.fromScene(o,.04);return r.dispose(),a.dispose(),e.dispose(),n}catch(e){return console.warn("[IncursionFX] Procedural PMREM environment skipped:",e),null}}function Kt(s,e){e&&(e.toneMapping=Be,e.toneMappingExposure=.94,e.outputColorSpace=rt,e.shadowMap.enabled=!0,e.shadowMap.type=nt);const o=e?jt(e):null;o&&(s.environment=o.texture,"environmentIntensity"in s&&(s.environmentIntensity=.65));const r=new W(3828336),a=new W(5792622),t=new W(10910806),n=new W().copy(a),h=new lt(a.getHex(),.0024);s.fog=h;const f=new ue;f.name="FX_IncursionLights";const w=new Fe(16765588,1.85);w.position.set(90,110,60),w.castShadow=!0,w.shadow.mapSize.set(2048,2048),w.shadow.camera.near=12,w.shadow.camera.far=330,w.shadow.camera.left=-125,w.shadow.camera.right=125,w.shadow.camera.top=125,w.shadow.camera.bottom=-125,w.shadow.bias=-4e-4,w.shadow.normalBias=.06,f.add(w);const m=new Fe(7911644,.72);m.position.set(-90,75,-50),f.add(m);const C=new ct(16176548,2768206,.68);f.add(C);const D=[{name:"Light_ManorViolet",color:12080639,intensity:38,distance:50,pos:[-74,15,-18],pulseAmp:.14,pulseFreq:2.8},{name:"Light_RVRift",color:12868863,intensity:18,distance:26,pos:[-16,3.2,28],pulseAmp:.18,pulseFreq:3.6},{name:"Light_CitadelCore",color:16760405,intensity:85,distance:80,pos:[0,38,-42],pulseAmp:.12,pulseFreq:2.1},{name:"Light_ArmillaryGold",color:16760672,intensity:24,distance:34,pos:[-45,5.5,-28],pulseAmp:.08,pulseFreq:1.7},{name:"Light_HoloCyan",color:3993343,intensity:38,distance:46,pos:[74,6.8,-18],pulseAmp:.12,pulseFreq:2.4},{name:"Light_BioPodsCyan",color:3729663,intensity:24,distance:36,pos:[44,6.5,24],pulseAmp:.1,pulseFreq:1.9}],p=[];for(const g of D){const P=new ut(g.color,g.intensity,g.distance,1.55);P.name=g.name,P.position.set(g.pos[0],g.pos[1],g.pos[2]),f.add(P),p.push({light:P,baseIntensity:g.intensity,pulseAmp:g.pulseAmp,pulseFreq:g.pulseFreq})}s.add(f);const i=St(s),v=Rt(s),l=It(s),u=Qt(s);let d=null,b=null,A=null,$=null,Q=!0,J=!1,j=0,ee=0;const te=new oe;function Z(g){if(!e||!g||J)return!1;e.getSize(te);const P=Math.max(1,Math.floor(te.x)),G=Math.max(1,Math.floor(te.y));if(d)b.camera!==g&&(b.camera=g),(P!==j||G!==ee)&&K(P,G);else try{d=new wt(e),d.setPixelRatio(Math.min(e.getPixelRatio(),2)),d.setSize(P,G),b=new xt(s,g),d.addPass(b),A=new ve(new oe(P,G),.38,.52,.96),A.enabled=Q,d.addPass(A),$=new bt,d.addPass($),j=P,ee=G}catch(N){return console.warn("[IncursionFX] EffectComposer fallback to direct render:",N),J=!0,d=null,!1}return!0}function K(g,P){const G=Math.max(1,Math.floor(g||1)),N=Math.max(1,Math.floor(P||1));if(j=G,ee=N,e){const I=Math.min(e.getPixelRatio(),2);u.setPixelRatio(I),d&&(d.setPixelRatio(I),d.setSize(G,N))}A&&A.resolution.set(G,N)}function S(g){Q=!!g,A&&(A.enabled=Q)}function U(g,P){let G=0,N=0,I=!1;if(P&&(P.position&&(G=P.position.x||0,N=P.position.y||0),(P.zone==="highway"||N>13)&&(I=!0)),G<0){const we=Math.min(1,Math.abs(G)/55);n.copy(a).lerp(r,we)}else{const we=Math.min(1,G/55);n.copy(a).lerp(t,we)}const ie=Math.min(1,(g||.016)*2.5);h.color.lerp(n,ie);const le=I?.00175:.0024;h.density+=(le-h.density)*ie}function c(g,P,G){const N=Math.min(Math.max(g||.016,.001),.1),I=P||0;i.update(I),v.update(N,I),l.update(N,I),u.update(N,I,G),U(N,G);for(let ie=0;ie<p.length;ie++){const le=p[ie];le.light.intensity=le.baseIntensity*(1+Math.sin(I*le.pulseFreq+ie*1.7)*le.pulseAmp)}}function y(g){!e||!g||(Z(g)?d.render():e.render(s,g))}function T(){i.dispose(),v.dispose(),l.dispose(),u.dispose(),s.remove(f),o&&(s.environment===o.texture&&(s.environment=null),o.dispose()),d&&(d.dispose(),d=null)}return{enhanceLoadedScene:l.enhanceLoadedScene,emitSparks:u.emitSparks,emitBamfBurst:u.emitBamfBurst,updateBoostTrail:u.updateBoostTrail,update:c,render:y,setBloomEnabled:S,resize:K,dispose:T}}export{Kt as createIncursionEnvironment};
