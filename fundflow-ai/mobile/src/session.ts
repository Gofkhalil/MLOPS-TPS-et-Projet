import * as SecureStore from 'expo-secure-store';
const TOKEN_KEY='fundflow_access_token';
export const readSessionToken=()=>SecureStore.getItemAsync(TOKEN_KEY);
export const saveSessionToken=(token:string)=>SecureStore.setItemAsync(TOKEN_KEY,token);
export const clearSessionToken=()=>SecureStore.deleteItemAsync(TOKEN_KEY);
