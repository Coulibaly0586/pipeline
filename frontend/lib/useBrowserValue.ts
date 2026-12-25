import { useSyncExternalStore } from "react";

const noSubscribe = () => () => {};

/**
 * Lit une valeur qui n'existe que dans le navigateur (localStorage, attribut
 * posé par un script du <head>…) sans setState dans un useEffect.
 * Côté serveur et pendant l'hydratation : serverValue ; ensuite : read().
 * read() doit renvoyer une valeur primitive (comparée avec Object.is).
 */
export function useBrowserValue<T extends string | number | boolean | null>(read: () => T, serverValue: T): T {
  return useSyncExternalStore(noSubscribe, read, () => serverValue);
}
