import {createContext,useContext} from 'react';

// The open institute ({inst, reload}) for every tab inside an institute's space.
export const InstituteContext=createContext(null);
export const useInstitute=()=>useContext(InstituteContext);
