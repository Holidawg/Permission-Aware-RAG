export default {
  base: '/app/',
  server: { proxy: { '^/(login|logout|me|chat)$': 'http://127.0.0.1:8000' } }
}
