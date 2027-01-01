// OpenGL ES 3 for the game in WebAssembly, answered by WebGL 2. The game knows numbers where WebGL has objects,
// so this keeps a list of them; nothing else happens here.
export function glHost(gl, memory) {
  let u8, i32, u32, f32, u16, i16; const fresh = () => { const b = memory(); if (u8?.buffer !== b) { u8 = new Uint8Array(b); i32 = new Int32Array(b); u32 = new Uint32Array(b); f32 = new Float32Array(b); u16 = new Uint16Array(b); i16 = new Int16Array(b); } };
  const all = [null], free = [], put = (o) => { const i = free.pop() ?? all.length; all[i] = o; return i; }, drop = (i) => { if (i) { all[i] = null; free.push(i); } };
  // One list holds all kinds of things, so something is only let go of as what it is.
  const is = (kind, i) => all[i] instanceof kind;
  const places = [], text = (p) => { p >>>= 0; let e = p; while (u8[e]) e++; return new TextDecoder().decode(u8.subarray(p, e)); };
  const make = (f) => (n, p) => { fresh(); for (let i = 0; i < n; i++) u32[(p >>> 2) + i] = put(gl[f]()); };
  const lose = (f, kind) => (n, p) => { fresh(); for (let i = 0; i < n; i++) { const k = u32[(p >>> 2) + i]; if (is(kind, k)) { gl[f](all[k]); drop(k); } } };
  const log = (get) => (o, most, n, p) => { fresh(); const t = new TextEncoder().encode(gl[get](all[o]) ?? '').subarray(0, most); u8.set(t, p >>> 0); i32[n >>> 2] = t.length; };
  const answer = (p, v) => { fresh(); i32[p >>> 2] = v === true ? 1 : v === false ? 0 : v; };
  const wide = gl.getExtension('EXT_texture_filter_anisotropic'), most = wide ? gl.getParameter(wide.MAX_TEXTURE_MAX_ANISOTROPY_EXT) : 1;
  gl.getExtension('EXT_color_buffer_float'); gl.getExtension('EXT_color_buffer_half_float'); gl.getExtension('OES_texture_float_linear');
  // Pictures come as bytes or as half floats.
  const dots = (kind, p) => kind === 0x140B ? [u16, p >>> 1] : [u8, p >>> 0];
  const list = (n, p) => Array.from(u32.subarray(p >>> 2, (p >>> 2) + n));
  const g = {
    glGetError: () => gl.getError(), glGetIntegerv: (k, p) => answer(p, gl.getParameter(k)),
    glViewport: (x, y, w, h) => gl.viewport(x, y, w, h), glScissor: (x, y, w, h) => gl.scissor(x, y, w, h), glEnable: (k) => gl.enable(k), glDisable: (k) => gl.disable(k),
    glClearColor: (r, a, b, c) => gl.clearColor(r, a, b, c), glClear: (m) => gl.clear(m), glFinish: () => gl.finish(),
    glCreateShader: (k) => put(gl.createShader(k)), glShaderSource: (s, n, p) => { fresh(); gl.shaderSource(all[s], text(u32[p >>> 2])); }, glCompileShader: (s) => gl.compileShader(all[s]),
    glGetShaderiv: (s, k, p) => answer(p, gl.getShaderParameter(all[s], k)), glGetShaderInfoLog: log('getShaderInfoLog'), glDeleteShader: (s) => { gl.deleteShader(all[s]); drop(s); },
    glCreateProgram: () => put(gl.createProgram()), glAttachShader: (p, s) => gl.attachShader(all[p], all[s]), glLinkProgram: (p) => gl.linkProgram(all[p]),
    glGetProgramiv: (o, k, p) => answer(p, gl.getProgramParameter(all[o], k)), glGetProgramInfoLog: log('getProgramInfoLog'), glDeleteProgram: (p) => { if (is(WebGLProgram, p)) { gl.deleteProgram(all[p]); drop(p); } }, glUseProgram: (p) => gl.useProgram(all[p]),
    glGetUniformLocation: (p, n) => { fresh(); const at = gl.getUniformLocation(all[p], text(n)); return at ? places.push(at) - 1 : -1; },
    glUniform1i: (a, x) => gl.uniform1i(places[a], x), glUniform1f: (a, x) => gl.uniform1f(places[a], x), glUniform2f: (a, x, y) => gl.uniform2f(places[a], x, y), glUniform3f: (a, x, y, z) => gl.uniform3f(places[a], x, y, z), glUniform4f: (a, x, y, z, w) => gl.uniform4f(places[a], x, y, z, w),
    glUniform3fv: (a, n, p) => { fresh(); gl.uniform3fv(places[a], f32, p >>> 2, n * 3); }, glUniform4fv: (a, n, p) => { fresh(); gl.uniform4fv(places[a], f32, p >>> 2, n * 4); }, glUniformMatrix4fv: (a, n, t, p) => { fresh(); gl.uniformMatrix4fv(places[a], !!t, f32, p >>> 2, n * 16); },
    glGetUniformBlockIndex: (p, n) => { fresh(); return gl.getUniformBlockIndex(all[p], text(n)); }, glUniformBlockBinding: (p, b, to) => gl.uniformBlockBinding(all[p], b, to),
    glGenBuffers: make('createBuffer'), glBindBuffer: (k, b) => gl.bindBuffer(k, all[b]), glBindBufferBase: (k, i, b) => gl.bindBufferBase(k, i, all[b]), glDeleteBuffers: lose('deleteBuffer', WebGLBuffer),
    glBufferData: (k, n, p, how) => { fresh(); if (p) gl.bufferData(k, u8, how, p >>> 0, n >>> 0); else gl.bufferData(k, n >>> 0, how); }, glBufferSubData: (k, at, n, p) => { fresh(); gl.bufferSubData(k, at >>> 0, u8, p >>> 0, n >>> 0); },
    glGenVertexArrays: make('createVertexArray'), glBindVertexArray: (a) => gl.bindVertexArray(all[a]), glDeleteVertexArrays: lose('deleteVertexArray', WebGLVertexArrayObject),
    glVertexAttribPointer: (i, n, k, norm, step, at) => gl.vertexAttribPointer(i, n, k, !!norm, step, at), glEnableVertexAttribArray: (i) => gl.enableVertexAttribArray(i), glVertexAttribDivisor: (i, n) => gl.vertexAttribDivisor(i, n),
    glDrawArrays: (m, a, n) => gl.drawArrays(m, a, n), glDrawElements: (m, n, k, at) => gl.drawElements(m, n, k, at), glDrawElementsInstanced: (m, n, k, at, c) => gl.drawElementsInstanced(m, n, k, at, c),
    glGenTextures: make('createTexture'), glBindTexture: (k, t) => gl.bindTexture(k, all[t]), glActiveTexture: (u) => gl.activeTexture(u), glTexParameteri: (k, n, v) => gl.texParameteri(k, n, v), glDeleteTextures: lose('deleteTexture', WebGLTexture),
    glTexParameterf: (k, n, v) => { if (n !== 0x84FE) gl.texParameterf(k, n, v); else if (wide) gl.texParameterf(k, n, Math.min(v, most)); }, glPixelStorei: (n, v) => gl.pixelStorei(n, v), glGenerateMipmap: (k) => gl.generateMipmap(k),
    glTexStorage2D: (k, l, f, w, h) => gl.texStorage2D(k, l, f, w, h), glTexStorage3D: (k, l, f, w, h, d) => gl.texStorage3D(k, l, f, w, h, d),
    glTexSubImage2D: (k, l, x, y, w, h, f, t, p) => { fresh(); gl.texSubImage2D(k, l, x, y, w, h, f, t, ...dots(t, p)); }, glTexSubImage3D: (k, l, x, y, z, w, h, d, f, t, p) => { fresh(); gl.texSubImage3D(k, l, x, y, z, w, h, d, f, t, ...dots(t, p)); },
    glGenFramebuffers: make('createFramebuffer'), glBindFramebuffer: (k, f) => gl.bindFramebuffer(k, all[f]), glFramebufferTexture2D: (k, to, of, t, l) => gl.framebufferTexture2D(k, to, of, all[t], l), glCheckFramebufferStatus: (k) => gl.checkFramebufferStatus(k), glFramebufferRenderbuffer: (k, to, of, s) => gl.framebufferRenderbuffer(k, to, of, all[s]), glDeleteFramebuffers: lose('deleteFramebuffer', WebGLFramebuffer),
    glDrawBuffers: (n, p) => { fresh(); gl.drawBuffers(list(n, p)); }, glReadBuffer: (b) => gl.readBuffer(b), glGenRenderbuffers: make('createRenderbuffer'), glBindRenderbuffer: (k, s) => gl.bindRenderbuffer(k, all[s]), glRenderbufferStorageMultisample: (k, n, f, w, h) => gl.renderbufferStorageMultisample(k, n, f, w, h), glDeleteRenderbuffers: lose('deleteRenderbuffer', WebGLRenderbuffer),
    glBlitFramebuffer: (...a) => gl.blitFramebuffer(...a), glInvalidateFramebuffer: (k, n, p) => { fresh(); gl.invalidateFramebuffer(k, list(n, p)); },
    glColorMask: (r, a, b, c) => gl.colorMask(!!r, !!a, !!b, !!c), glDepthMask: (on) => gl.depthMask(!!on), glDepthFunc: (f) => gl.depthFunc(f), glBlendFunc: (a, b) => gl.blendFunc(a, b), glBlendFuncSeparate: (a, b, c, d) => gl.blendFuncSeparate(a, b, c, d), glBlendEquation: (e) => gl.blendEquation(e), glPolygonOffset: (a, b) => gl.polygonOffset(a, b), glCullFace: (f) => gl.cullFace(f),
    glReadPixels: (x, y, w, h, f, t, p) => { fresh(); gl.readPixels(x, y, w, h, f, t, u8, p >>> 0); },
  };
  return g;
}
