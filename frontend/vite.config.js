// import react from '@vitejs/plugin-react'
// import { defineConfig } from 'vite'

// // https://vite.dev/config/
// export default defineConfig({
//   devtools: {
//     // Remove this `apply` property to enable devtools for build as well
//     apply: 'serve',
//   },
//   plugins: [react()],
// })


import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

// Same as the curriculum's Tailwind lesson: the React plugin plus the Tailwind plugin.
// No dev-server proxy: like the curriculum's full-stack Docker lesson, `npm run watcher`
// rebuilds dist/ and Nginx serves it at http://localhost, passing /api/ to Django.
export default defineConfig({
  plugins: [react(), tailwindcss()],
})