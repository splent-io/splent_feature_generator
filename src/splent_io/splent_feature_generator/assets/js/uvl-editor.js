// uvl-editor.js: the read-only UVL viewer of the "View" dialogs, on the
// random wizard's step 6 and on the LLM page.
//
// CodeMirror 5 and the addons the viewer uses come from npm (codemirror in
// frontend/package.json), bundled here with their stylesheets, and only on
// the generator's pages: its .CodeMirror rules are global class names. It
// is no global of the page either (window.CodeMirror stays another
// feature's to set). The dataset workbench ships its own copy of this
// setup with different sizing rules, so no template is shared with it, but
// the UVL mode below mirrors the one of the dataset view and should stay
// in sync. Its styling (.uvl-preview) is in assets/css/generator.css,
// which both pages link.

import CodeMirror from "codemirror";
import "codemirror/addon/mode/simple.js";
import "codemirror/addon/fold/foldcode.js";
import "codemirror/addon/fold/foldgutter.js";
import "codemirror/addon/fold/indent-fold.js";
import "codemirror/lib/codemirror.css";
import "codemirror/addon/fold/foldgutter.css";

// The UVL mode, defined once: the bundle runs once per page, and a step the
// wizard swaps in never loads it again.
if (!(CodeMirror.modes && CodeMirror.modes.uvl)) {
    CodeMirror.defineSimpleMode("uvl", {
        start: [
            { regex: /\/\/.*/, token: "uvl-comment" },
            { regex: /"(?:[^\\"]|\\.)*"?/, token: "uvl-string" },
            { regex: /\b(?:features|constraints|include|namespace|imports|as)\b/, token: "uvl-keyword" },
            { regex: /\b(?:mandatory|optional|alternative|or|cardinality)\b/, token: "uvl-type" },
            { regex: /\b(?:Boolean|Integer|Real|String)\b/, token: "uvl-type" },
            { regex: /\b(?:true|false)\b/, token: "uvl-atom" },
            { regex: /\b\d+(?:\.\d+)?\b/, token: "uvl-number" },
            { regex: /(?:=>|<=>|==|!=|<=|>=|&&|\|\||!|=|\+|-|\*|\/|<|>)/, token: "uvl-op" }
        ],
        meta: { lineComment: "//" }
    });
}

// Copies `text` to the clipboard and flashes the triggering button with a
// brief success state so the user sees something happened. Shared by both
// generator preview modals. The flash swaps the button's outline colour
// for a solid one and puts it back, and a click during it is ignored, so
// the button never keeps the flash as its look.
window.copyUvlToClipboard = window.copyUvlToClipboard || async function (btn, text) {
    if (btn.dataset.flashing) return;
    const original = btn.innerHTML;
    const originalClass = btn.className;
    const icon = (name) => (window.generatorUi ? window.generatorUi.icon(name, "me-1") : "");
    const flash = (html, cls) => {
        btn.dataset.flashing = "true";
        btn.innerHTML = html;
        btn.className = originalClass.replace(/\bbtn-outline-[a-z]+\b/, cls);
        setTimeout(() => {
            btn.innerHTML = original;
            btn.className = originalClass;
            delete btn.dataset.flashing;
        }, 1200);
    };
    try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(text);
        } else {
            // Legacy fallback for older browsers / non-secure contexts.
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.setAttribute("readonly", "");
            ta.style.position = "absolute";
            ta.style.left = "-9999px";
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            document.body.removeChild(ta);
        }
        flash(icon("check") + "Copied", "btn-success");
    } catch (e) {
        console.error("Clipboard copy failed:", e);
        flash(icon("x-circle") + "Failed", "btn-danger");
    }
};

// Factory used by the generator pages to stand up a read-only UVL viewer
// inside their preview modal. Reuses a single editor instance per host
// element so re-opening the modal with a different variant just swaps the
// buffer instead of re-instantiating CodeMirror.
// Without this bundle (it did not load) the helper stays undefined and both
// pages draw the UVL in a plain <pre> instead.
window.createUvlPreviewEditor = window.createUvlPreviewEditor || function (host, content, cached) {
    if (cached && cached.getDoc) {
        cached.setValue(content || "");
        // Reset scroll and refresh layout: the modal is display:none
        // while hidden, so CodeMirror measures wrong until it becomes
        // visible. Callers invoke .refresh() after Bootstrap's
        // shown.bs.modal event too; this is a best-effort pre-paint.
        cached.scrollTo(0, 0);
        cached.refresh();
        return cached;
    }
    // host is an empty <div class="uvl-preview">: we create a textarea
    // inside it and upgrade to CodeMirror.
    host.innerHTML = "";
    const ta = document.createElement("textarea");
    ta.value = content || "";
    host.appendChild(ta);
    return CodeMirror.fromTextArea(ta, {
        mode: "uvl",
        lineNumbers: true,
        readOnly: true,
        tabSize: 2,
        indentUnit: 2,
        lineWrapping: false,
        foldGutter: true,
        gutters: ["CodeMirror-linenumbers", "CodeMirror-foldgutter"],
        viewportMargin: Infinity
    });
};
