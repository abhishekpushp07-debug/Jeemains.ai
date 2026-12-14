// Sign-out (owner, 6 Dec): a student who signs out on a page that needs sign-in lands on the public home page ('/'), not on the
// login page. Only that one page, only until '/' opens; staff pages keep their owner login, a lapsed session still asks to sign in.
let from=null;
export const leaving=path=>{from=path;};
export const stay=()=>{from=null;};
export const leavingHere=path=>from!==null&&from===path;
