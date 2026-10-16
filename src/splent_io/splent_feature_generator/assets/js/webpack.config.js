const path = require('path');
// Resolved from the product root, where feature:compile runs webpack: the
// feature has no node_modules of its own.
const webpack = require(require.resolve('webpack', { paths: [process.cwd()] }));

module.exports = {
  entry: path.resolve(__dirname, './scripts.js'),
  output: {
    filename: 'generator.bundle.js',
    path: path.resolve(__dirname, '../dist'),
    module: true
  },
  mode: 'development',
  devtool: 'source-map',

  experiments: {
    topLevelAwait: true,
    asyncWebAssembly: true,
    outputModule: true
  },

  resolve: {
    fallback: {
      fs: false,
      'fs/promises': false,
      child_process: false,
      crypto: false,
      url: false,
      vm: false,
      path: false
    },
    extensions: ['.mjs', '.js', '.json', '.wasm'],
    mainFields: ['browser', 'module', 'main'],
    // webpack runs from the product root and a feature cannot add to the
    // product's node_modules, so the three libraries scripts.js imports
    // ship in assets/vendor (the builds their package.json points at).
    alias: {
      jszip$: path.resolve(__dirname, '../vendor/jszip-3.10.1.min.js'),
      'file-saver$': path.resolve(__dirname, '../vendor/file-saver-2.0.5.min.js'),
      nouislider$: path.resolve(__dirname, '../vendor/nouislider-15.8.1.min.mjs'),
    },
  },

  module: {
    rules: [
      { test: /\.wasm$/, type: 'webassembly/async' },
      { test: /\.m?js$/, resolve: { fullySpecified: false } },
    ]
  },

  plugins: [
    new webpack.IgnorePlugin({ resourceRegExp: /^node:/ })
  ]
};
