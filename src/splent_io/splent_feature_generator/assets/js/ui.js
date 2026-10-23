// ui.js — what the generator's pages ask of the shell's Bootstrap.
//
// The pages render inside whatever application shell the product draws,
// and that shell brings Bootstrap's JavaScript as window.bootstrap. Bootstrap
// starts no tooltip or popover by itself: the previous shell's KTApp did it
// for every page, so the generator never had to. Now the generator starts
// its own, once the page is parsed and again on every step the wizard swaps
// in (wizard-spa.js), and getOrCreateInstance keeps a shell that starts
// them too from starting any twice.

(function () {
    "use strict";

    const SELECTOR = '[data-bs-toggle="tooltip"], [data-bs-toggle="popover"]';

    function each(root, callback) {
        const bootstrap = window.bootstrap;
        if (!bootstrap || !root) return;
        root.querySelectorAll(SELECTOR).forEach((el) => {
            const kind = el.getAttribute("data-bs-toggle") === "popover" ? bootstrap.Popover : bootstrap.Tooltip;
            if (kind) callback(kind, el);
        });
    }

    // Tooltips and popovers asked for with data-bs-toggle inside root.
    function startTooltips(root) {
        each(root, (kind, el) => kind.getOrCreateInstance(el));
    }

    // Before root leaves the page, so a tooltip open at that moment does not
    // stay behind on top of the step that replaces it.
    function disposeTooltips(root) {
        each(root, (kind, el) => {
            const instance = kind.getInstance(el);
            if (instance) instance.dispose();
        });
    }

    window.generatorUi = { startTooltips, disposeTooltips };

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => startTooltips(document));
    } else {
        startTooltips(document);
    }
})();
