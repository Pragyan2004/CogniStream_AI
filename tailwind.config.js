/** Classes are picked up from every file that writes HTML. */
module.exports = {
    content: ["./templates/**/*.html", "./static/js/**/*.js", "./app.py", "./features.py"],
    theme: { extend: {} },
    plugins: [require("@tailwindcss/typography")],
};
