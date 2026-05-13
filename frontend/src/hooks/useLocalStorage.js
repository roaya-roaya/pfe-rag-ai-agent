/**
 * useLocalStorage Hook — Persist data in localStorage.
 * 
 * Provides get/set/clear operations with automatic
 * JSON serialization/deserialization.
 */

import { useState, useCallback, useRef } from 'react';

/**
 * Custom hook for localStorage persistence.
 * 
 * Uses a ref to track the latest value so that functional updates
 * (prev => newValue) always work with current data, avoiding stale closures.
 * 
 * @param {string} key - The localStorage key
 * @param {*} initialValue - Default value if key doesn't exist
 * @returns {[value, setValue, clearValue]} Stateful value, setter, and clear function
 */
export function useLocalStorage(key, initialValue) {
  // Initialize state from localStorage or use default
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.warn(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  // Ref always holds the latest value — avoids stale closure issues
  const valueRef = useRef(storedValue);

  // Save to both state, ref, and localStorage
  const setValue = useCallback((value) => {
    try {
      const valueToStore = value instanceof Function ? value(valueRef.current) : value;
      valueRef.current = valueToStore;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.warn(`Error saving to localStorage key "${key}":`, error);
    }
  }, [key]);

  // Clear the stored value
  const clearValue = useCallback(() => {
    try {
      valueRef.current = initialValue;
      setStoredValue(initialValue);
      window.localStorage.removeItem(key);
    } catch (error) {
      console.warn(`Error clearing localStorage key "${key}":`, error);
    }
  }, [key, initialValue]);

  return [storedValue, setValue, clearValue];
}
