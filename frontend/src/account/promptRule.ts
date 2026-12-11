// The pop-up rule, pure (unit-tested in promptRule.test.ts): signed-in students never see it; after "Not now"
// (skip = 3) the next 3 finished games pass quietly, then it may show again.
export type PromptState = { skip: number };
export const START: PromptState = { skip: 0 };

export function promptAfterGame(state: PromptState, ctx: { signedIn: boolean }): { next: PromptState; show: boolean } {
  if (ctx.signedIn) return { next: state, show: false };
  if (state.skip > 0) return { next: { skip: state.skip - 1 }, show: false };
  return { next: state, show: true };
}
