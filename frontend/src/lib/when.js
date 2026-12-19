// Owner-card times: the backend's now() is epoch seconds; ms numbers and ISO strings are accepted too.
export const toDate = (t) => new Date(typeof t === 'number' && t < 1e12 ? t * 1000 : t);
export const when = (t, none = 'abhi tak nahi') => (t ? toDate(t).toLocaleString('en-IN') : none);
