import { useEffect, useState } from "react";
import { getPublicContent } from "../services/publicContent";

export default function usePublicContent(collection) {
  const [content, setContent] = useState({
    items: [],
    loading: true,
    source: "api",
    notice: "",
  });

  useEffect(() => {
    let active = true;

    getPublicContent(collection).then((result) => {
      if (active) {
        setContent({ ...result, loading: false });
      }
    });

    return () => {
      active = false;
    };
  }, [collection]);

  return content;
}
