// CommonJS, so `require()` finds the packages that the pre-commit hook installs,
// which aren't in this project's `node_modules`.
const js = require("@eslint/js")
const reactHooks = require("eslint-plugin-react-hooks")
const { defineConfig, globalIgnores } = require("eslint/config")
const tseslint = require("typescript-eslint")

module.exports = defineConfig([
  globalIgnores(["build"]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      js.configs.recommended,
      tseslint.configs.recommended,
      reactHooks.configs.flat.recommended,
    ],
  },
])
