module.exports = {
  testEnvironment: 'node',
  roots: ['<rootDir>/test'],
  testMatch: ['**/*.test.ts'],
  transform: {
    // 타입 검사는 `npm run build`(tsc)가 맡는다. ts-jest가 다시 하면 메모리가 부족해진다.
    '^.+\\.tsx?$': ['ts-jest', { tsconfig: 'tsconfig.test.json' }]
  }
};
