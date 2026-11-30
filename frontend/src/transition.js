import { useCallback, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let origin = { x: window.innerWidth / 2, y: window.innerHeight / 2 };

/** Navigate with the new page opening as a circle from the last place the person clicked. */
export function usePageChange() {
  const navigate = useNavigate();
  return useCallback(
    (to, options) => {
      if (!document.startViewTransition || reduced()) {
        navigate(to, options);
        return;
      }
      const root = document.documentElement;
      root.style.setProperty("--tx", `${origin.x}px`);
      root.style.setProperty("--ty", `${origin.y}px`);
      document.startViewTransition(() => {
        navigate(to, options);
        // give React a moment to render the new page before the browser captures it
        return new Promise((resolve) => setTimeout(resolve, 90));
      });
    },
    [navigate],
  );
}

/** Apply the transition to every internal link on the site. */
export function useLinkTransitions() {
  const change = usePageChange();
  const { pathname } = useLocation();
  useEffect(() => {
    const remember = (e) => {
      origin = { x: e.clientX, y: e.clientY };
    };
    const click = (e) => {
      const link = e.target.closest?.("a[href]");
      if (!link || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const href = link.getAttribute("href");
      if (!href.startsWith("/") || link.target || link.hasAttribute("download") || href === pathname) return;
      e.preventDefault();
      if (e.detail === 0) {
        const box = link.getBoundingClientRect(); // keyboard: open from the link itself
        origin = { x: box.x + box.width / 2, y: box.y + box.height / 2 };
      }
      change(href);
    };
    window.addEventListener("pointerdown", remember, true);
    document.addEventListener("click", click, true);
    return () => {
      window.removeEventListener("pointerdown", remember, true);
      document.removeEventListener("click", click, true);
    };
  }, [change, pathname]);
}
