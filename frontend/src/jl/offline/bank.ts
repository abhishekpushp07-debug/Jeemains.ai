// Phase 23: the lobby asks for the phone's own chapter list only while the server's catalog cannot be read. Wit Cards
// keeps its offline cards in src/rapid/bank (dealt from there by the Solo Sprint); the lobby waits for the catalog.
import type { CatalogSubject } from "../rapid/scope";

export const useBank = (): { ready: boolean; subjects: CatalogSubject[] } => ({ ready: false, subjects: [] });
