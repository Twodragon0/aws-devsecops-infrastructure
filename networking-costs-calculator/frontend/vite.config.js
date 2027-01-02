import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  // 이 프로젝트는 JSX와 타입 표기를 .js 파일에 쓴다.
  esbuild: {
    loader: 'tsx',
    include: /src\/.*\.js$/,
    exclude: [],
    // Main.js와 Calc.js는 display를 일부러 두 번 쓴다.
    logOverride: { 'duplicate-object-key': 'silent' },
  },
  // 개발 서버가 의존성을 미리 찾을 때도 같은 규칙으로 읽는다.
  optimizeDeps: { esbuildOptions: { loader: { '.js': 'tsx' } } },
  // deploy.sh와 CDK FrontendStack이 build 폴더를 배포한다.
  build: { outDir: 'build' },
  test: {
    environment: 'jsdom',
    setupFiles: './src/test-setup.js',
    // 배포 설정이 있는 컴퓨터에서도 테스트는 실제 주소를 쓰지 않는다.
    alias: [{ find: /^\.\/aws-exports$/, replacement: fileURLToPath(new URL('./src/aws-exports.test-stub.js', import.meta.url)) }],
  },
});
