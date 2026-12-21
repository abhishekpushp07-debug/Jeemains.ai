"use strict";
// Phase 90 (REQ-9001..9016): Match engine types. Pure TypeScript - no React / React Native / Expo import anywhere
// in src/match/engine/, so the folder lifts out as a package (F-57). Every value is plain JSON (serialisable).
Object.defineProperty(exports, "__esModule", { value: true });
exports.DIRS = void 0;
exports.DIRS = ["up", "down", "left", "right"];
