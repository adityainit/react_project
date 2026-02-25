import axios from "axios";
import type {Role}  from "./types";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export const setHeaders = (role: Role, user: string) => {
  API.defaults.headers.common["x-role"] = role;
  API.defaults.headers.common["x-user"] = user;
};

export default API;