const path = require("path");

module.exports = {
  entry: "./src/index.ts",
  output: {
    path: path.resolve(__dirname, "dash_dockview"),
    filename: "dash_dockview.min.js",
    library: { name: "dash_dockview", type: "window" },
  },
  resolve: { extensions: [".ts", ".tsx", ".js"] },
  module: {
    rules: [
      {
        test: /\.tsx?$/,
        use: {
          loader: "ts-loader",
          options: { compilerOptions: { noEmit: false } },
        },
        exclude: /node_modules/,
      },
      { test: /\.css$/, use: ["style-loader", "css-loader"] },
    ],
  },
  externals: {
    react: "React",
    "react-dom": "ReactDOM",
    "react/jsx-runtime": "ReactJSXRuntime",
    "react/jsx-dev-runtime": "ReactJSXRuntime",
  },
};
