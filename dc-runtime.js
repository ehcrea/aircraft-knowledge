/*
 * dc-runtime.js — a small standalone renderer for the Design Component
 * template used by the explorer (design/Main.dc.html).
 *
 * Supports what that file uses: {{dotted.path}} holes in text and attributes,
 * <sc-for list as>, <sc-if value>, event attributes (onClick, onMouseEnter,
 * onMouseLeave, onFocus, onBlur, onChange) and a DCLogic base class with
 * setState. Each render rebuilds the tree and patches the live DOM in place,
 * so focus, hover and input caret survive re-renders.
 */
(function () {
  'use strict';

  var HOLE = /\{\{\s*([^}]+?)\s*\}\}/g;
  var WHOLE = /^\{\{\s*([^}]+?)\s*\}\}$/;
  var EVENTS = { onclick: 'click', onmouseenter: 'mouseenter', onmouseleave: 'mouseleave', onfocus: 'focus', onblur: 'blur', onchange: 'input', oninput: 'input' };

  function lookup(path, scope) {
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
    var parts = path.split('.'), v = scope;
    for (var i = 0; i < parts.length; i++) {
      if (v == null) return undefined;
      v = v[parts[i]];
    }
    return v;
  }

  function interp(str, scope) {
    return str.replace(HOLE, function (_, p) {
      var v = lookup(p, scope);
      return v == null ? '' : String(v);
    });
  }

  function child(scope, extra) {
    var s = Object.create(scope);
    for (var k in extra) s[k] = extra[k];
    return s;
  }

  // Build fresh DOM nodes for a template node; returns an array.
  function build(node, scope) {
    if (node.nodeType === 3) return [document.createTextNode(interp(node.nodeValue, scope))];
    if (node.nodeType !== 1) return [];
    var tag = node.localName;
    if (tag === 'sc-if') {
      var cond = lookup((node.getAttribute('value') || '').replace(WHOLE, '$1'), scope);
      return cond ? buildChildren(node, scope) : [];
    }
    if (tag === 'sc-for') {
      var list = lookup((node.getAttribute('list') || '').replace(WHOLE, '$1'), scope) || [];
      var as = node.getAttribute('as') || 'item', out = [];
      for (var i = 0; i < list.length; i++) {
        var extra = { $index: i }; extra[as] = list[i];
        out = out.concat(buildChildren(node, child(scope, extra)));
      }
      return out;
    }
    var el = node.namespaceURI === 'http://www.w3.org/2000/svg'
      ? document.createElementNS(node.namespaceURI, node.localName)
      : document.createElement(tag);
    el.__h = {};
    for (var a = 0; a < node.attributes.length; a++) {
      var at = node.attributes[a], name = at.name, val = at.value;
      if (name.indexOf('hint-') === 0) continue;
      var m = WHOLE.exec(val);
      if (EVENTS[name]) { if (m) { var fn = lookup(m[1], scope); if (typeof fn === 'function') el.__h[EVENTS[name]] = fn; } continue; }
      var out2 = m ? lookup(m[1], scope) : interp(val, scope);
      if (out2 === undefined || out2 === null || out2 === false) continue;
      if (name === 'value' && tag === 'input') { el.__value = String(out2); }
      el.setAttribute(name, String(out2));
    }
    var kids = buildChildren(node, scope);
    for (var k = 0; k < kids.length; k++) el.appendChild(kids[k]);
    return [el];
  }

  function buildChildren(node, scope) {
    var src = node.localName === 'template' ? node.content : node, out = [];
    for (var c = src.firstChild; c; c = c.nextSibling) out = out.concat(build(c, scope));
    return out;
  }

  // Patch live node `a` to match fresh node `b`.
  function same(a, b) { return a.nodeType === b.nodeType && a.nodeName === b.nodeName && a.namespaceURI === b.namespaceURI; }

  function patchAttrs(a, b) {
    var i, n;
    for (i = a.attributes.length - 1; i >= 0; i--) { n = a.attributes[i].name; if (!b.hasAttribute(n)) a.removeAttribute(n); }
    for (i = 0; i < b.attributes.length; i++) { n = b.attributes[i]; if (a.getAttribute(n.name) !== n.value) a.setAttribute(n.name, n.value); }
    if (b.__value !== undefined && a.value !== b.__value) a.value = b.__value;
    bind(a, b.__h);
  }

  function bind(el, handlers) {
    el.__h = handlers || {};
    if (!el.__bound) el.__bound = {};
    for (var t in el.__h) {
      if (!el.__bound[t]) {
        el.__bound[t] = true;
        el.addEventListener(t, (function (type) { return function (e) { var f = el.__h[type]; if (f) f(e); }; })(t));
      }
    }
  }

  function patchChildren(parent, fresh) {
    var live = Array.prototype.slice.call(parent.childNodes), i;
    for (i = 0; i < fresh.length; i++) {
      var a = live[i], b = fresh[i];
      if (!a) { parent.appendChild(adopt(b)); continue; }
      if (!same(a, b)) { parent.replaceChild(adopt(b), a); continue; }
      if (a.nodeType === 3) { if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue; continue; }
      patchAttrs(a, b);
      patchChildren(a, Array.prototype.slice.call(b.childNodes));
    }
    for (i = live.length - 1; i >= fresh.length; i--) parent.removeChild(live[i]);
  }

  // A brand-new node: wire up its handlers (and its descendants').
  function adopt(n) {
    if (n.nodeType === 1) {
      bind(n, n.__h);
      if (n.__value !== undefined) n.value = n.__value;
      for (var c = n.firstChild; c; c = c.nextSibling) adopt(c);
    }
    return n;
  }

  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (patch) {
    var p = typeof patch === 'function' ? patch(this.state, this.props) : patch;
    if (!this.__prevState) this.__prevState = this.state;
    this.state = Object.assign({}, this.state, p);
    if (this.__schedule) this.__schedule();
  };
  DCLogic.prototype.forceUpdate = function () { if (this.__schedule) this.__schedule(); };
  window.DCLogic = DCLogic;

  window.mountDC = function (Component, template, root, props) {
    var inst = new Component(props || {}), queued = false;
    function render() {
      queued = false;
      var prev = inst.__prevState;
      inst.__prevState = null;
      patchChildren(root, buildChildren(template, inst.renderVals()));
      if (prev && inst.componentDidUpdate) inst.componentDidUpdate(inst.props, prev);
    }
    inst.__schedule = function () { if (!queued) { queued = true; requestAnimationFrame(render); } };
    render();
    if (inst.componentDidMount) inst.componentDidMount();
    return inst;
  };
})();
