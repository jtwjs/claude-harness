import { QueryClient } from "@tanstack/react-query";

export interface CreateQueryClientOptions {
  retry?: boolean | number;
}

export const createQueryClient = ({ retry }: CreateQueryClientOptions = {}) =>
  new QueryClient({ defaultOptions: { queries: { retry } } });
