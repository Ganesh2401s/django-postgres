// theme/static_src/tailwind.config.js
module.exports = {
  content: [
    // Django templates
    "../../templates/**/*.html",
    "../../**/templates/**/*.html",
    // If you use classes in Python files
    "../../**/*.py",
  ],
  // ...
};
