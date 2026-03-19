// eslint-disable-next-line @typescript-eslint/no-var-requires
const { getDefaultConfig } = require("expo/metro-config");

const config = getDefaultConfig(__dirname);

// SVG transformer
config.transformer.babelTransformerPath = require.resolve(
  "react-native-svg-transformer"
);

// Remove svg from assets, add to source extensions so transformer handles it
config.resolver.assetExts = config.resolver.assetExts.filter(
  (ext) => ext !== "svg"
);
config.resolver.sourceExts = [...config.resolver.sourceExts, "svg"];

// Keep existing custom asset extensions for RDKit (txt, wasm)
config.resolver.assetExts = Array.from(
  new Set([...config.resolver.assetExts, "txt", "wasm"])
);

module.exports = config;