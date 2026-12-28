import { useState } from "react";

export function usePagination(initialPage = 1) {
  const [page, setPage] = useState(initialPage);
  const [totalPages, setTotalPages] = useState(1);
  const [totalCount, setTotalCount] = useState(0);

  const updateMeta = (current: number, pages: number, count: number) => {
    setPage(current || 1);
    setTotalPages(pages || 1);
    setTotalCount(count || 0);
  };

  return { page, totalPages, totalCount, setPage, updateMeta };
}
