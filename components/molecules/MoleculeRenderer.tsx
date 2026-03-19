import React, { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Text, View } from "react-native";
import WebView, { WebViewMessageEvent } from "react-native-webview";
import { Asset } from "expo-asset";

type MoleculeRendererProps = {
  smiles: string;
  size?: number;
};

type RenderStatus = "loading" | "ready" | "error";

function buildInjectedJS(smiles: string, size: number) {
  const payload = JSON.stringify({ smiles, size });
  return `
    (function () {
      try {
        window.__MR = window.__MR || {};
        window.__MR.pending = ${payload};
        if (typeof window.__MRSet === 'function') window.__MRSet(window.__MR.pending);
      } catch (e) {}
      true;
    })();
  `;
}

function buildHtml(smilesDrawerMinJs: string) {
  // Avoid prematurely closing the script tag when inlining JS.
  const safe = smilesDrawerMinJs.replace(/<\/script>/g, "<\\\\/script>");

  return `<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
    <style>
      html, body { margin: 0; padding: 0; background: transparent; }
      #wrap { width: 100vw; height: 100vh; display: flex; align-items: center; justify-content: center; }
      #svg { overflow: visible; }
      #error { font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif; font-size: 12px; color: #b00020; padding: 8px; white-space: pre-wrap; }
    </style>

    <script>
      ${safe}
    </script>

    <script>
      (function () {
        function post(type, payload) {
          try {
            window.ReactNativeWebView && window.ReactNativeWebView.postMessage(JSON.stringify({ type: type, payload: payload }));
          } catch (e) {}
        }

        function setWrapSize(px) {
          var wrap = document.getElementById('wrap');
          wrap.style.width = px + 'px';
          wrap.style.height = px + 'px';
        }

        function clearSvg(svg) {
          while (svg.firstChild) svg.removeChild(svg.firstChild);
        }

        function render(smiles, size) {
          var svg = document.getElementById('svg');
          var err = document.getElementById('error');
          err.textContent = '';
          clearSvg(svg);
          setWrapSize(size);

          if (!smiles) {
            post('ready', { ok: true });
            return;
          }

          try {
            var SD = window.SmilesDrawer;
            if (!SD) throw new Error('smiles-drawer not loaded');

            SD.parse(smiles, function (tree) {
              try {
                var drawer = new SD.SvgDrawer({ width: size, height: size });
                drawer.draw(tree, svg, 'light');
                svg.setAttribute('width', String(size));
                svg.setAttribute('height', String(size));
                svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
                post('ready', { ok: true });
              } catch (e) {
                var msg = String(e && e.message ? e.message : e);
                err.textContent = msg;
                post('ready', { ok: false, error: msg });
              }
            }, function (e) {
              var msg = String(e && e.message ? e.message : e);
              err.textContent = msg;
              post('ready', { ok: false, error: msg });
            });
          } catch (e) {
            var msg = String(e && e.message ? e.message : e);
            err.textContent = msg;
            post('ready', { ok: false, error: msg });
          }
        }

        window.__MR = window.__MR || { pending: null };
        window.__MRSet = function (payload) {
          window.__MR.pending = payload;
          var p = window.__MR.pending || { smiles: '', size: 300 };
          render(p.smiles || '', Number(p.size) || 300);
        };

        document.addEventListener('DOMContentLoaded', function () {
          if (window.__MR && window.__MR.pending) window.__MRSet(window.__MR.pending);
        });
      })();
    </script>
  </head>

  <body>
    <div id="wrap">
      <svg id="svg" xmlns="http://www.w3.org/2000/svg"></svg>
    </div>
    <div id="error"></div>
  </body>
</html>`;
}

export function MoleculeRenderer({ smiles, size = 300 }: MoleculeRendererProps) {
  const [status, setStatus] = useState<RenderStatus>("loading");
  const [error, setError] = useState<string>("");
  const [smilesDrawerJs, setSmilesDrawerJs] = useState<string | null>(null);

  const normalizedSize = useMemo(() => {
    const n = Number(size);
    return Number.isFinite(n) && n > 0 ? n : 300;
  }, [size]);

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");
    setError("");

    async function loadSmilesDrawer() {
      const jsAsset = Asset.fromModule(
        require("@/assets/smiles-drawer/smiles-drawer.min.js.txt")
      );

      await jsAsset.downloadAsync();
      const jsText = await fetch(jsAsset.localUri ?? jsAsset.uri).then((r) =>
        r.text()
      );

      if (!cancelled) setSmilesDrawerJs(jsText);
    }

    loadSmilesDrawer().catch((e) => {
      if (cancelled) return;
      setSmilesDrawerJs(null);
      setStatus("error");
      setError(String(e));
    });

    return () => {
      cancelled = true;
    };
  }, []);

  const html = useMemo(() => {
    if (!smilesDrawerJs) return null;
    return buildHtml(smilesDrawerJs);
  }, [smilesDrawerJs]);

  const injected = useMemo(
    () => buildInjectedJS(smiles, normalizedSize),
    [smiles, normalizedSize]
  );

  const onMessage = (e: WebViewMessageEvent) => {
    try {
      const msg = JSON.parse(e.nativeEvent.data);
      if (msg?.type === "ready") {
        if (msg?.payload?.ok) {
          setError("");
          setStatus("ready");
        } else {
          setError(String(msg?.payload?.error ?? "Render failed."));
          setStatus("error");
        }
      }
    } catch {
      // ignore
    }
  };

  if (!html) {
    return (
      <View
        style={{
          width: normalizedSize,
          height: normalizedSize,
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {status === "error" ? (
          <Text style={{ fontSize: 12 }}>{error}</Text>
        ) : (
          <ActivityIndicator />
        )}
      </View>
    );
  }

  if (status === "error") {
    return (
      <View
        style={{
          width: normalizedSize,
          height: normalizedSize,
          alignItems: "center",
          justifyContent: "center",
          padding: 8,
        }}
      >
        <Text style={{ fontSize: 12 }}>{error}</Text>
      </View>
    );
  }

  return (
    <View style={{ width: normalizedSize, height: normalizedSize }}>
      {status === "loading" ? (
        <View
          style={{
            position: "absolute",
            inset: 0,
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <ActivityIndicator />
        </View>
      ) : null}

      <WebView
        source={{ html }}
        originWhitelist={["*"]}
        style={{ backgroundColor: "transparent" }}
        injectedJavaScript={injected}
        onMessage={onMessage}
        onLoadStart={() => {
          setStatus("loading");
          setError("");
        }}
        javaScriptEnabled
        domStorageEnabled
        scrollEnabled={false}
        bounces={false}
        showsHorizontalScrollIndicator={false}
        showsVerticalScrollIndicator={false}
      />
    </View>
  );
}

