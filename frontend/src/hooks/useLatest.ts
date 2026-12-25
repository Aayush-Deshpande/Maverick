/* The engine a panel shows may change while a request is on its way. Requests keep the id they were made for and compare it
   with this one before they show the answer, so a slow answer for the previous engine never lands on the new one. */
import { useEffect, useRef } from 'react';

export function useLatest<T>(value: T) {
  const ref = useRef(value);
  useEffect(() => { ref.current = value; }, [value]);
  return ref;
}
