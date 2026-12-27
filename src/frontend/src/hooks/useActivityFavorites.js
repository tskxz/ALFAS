import { useEffect, useState } from "react";
import {
  addActivityFavorite,
  getFavoriteActivities,
  removeActivityFavorite,
} from "../services/activityFavorites";

export default function useActivityFavorites(enabled) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(enabled);
  const [pendingIds, setPendingIds] = useState(() => new Set());
  const [error, setError] = useState("");

  useEffect(() => {
    if (!enabled) {
      setItems([]);
      setLoading(false);
      setError("");
      return undefined;
    }

    let active = true;
    setLoading(true);
    setError("");

    getFavoriteActivities()
      .then((favorites) => {
        if (active) setItems(favorites);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [enabled]);

  async function toggleFavorite(activity) {
    if (pendingIds.has(activity.id)) return;

    const isFavorite = items.some((item) => item.id === activity.id);
    setPendingIds((current) => new Set(current).add(activity.id));
    setError("");

    try {
      if (isFavorite) {
        await removeActivityFavorite(activity.id);
        setItems((current) => current.filter((item) => item.id !== activity.id));
      } else {
        const favorite = await addActivityFavorite(activity.id);
        setItems((current) => (
          current.some((item) => item.id === favorite.id)
            ? current
            : [...current, favorite]
        ));
      }
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setPendingIds((current) => {
        const next = new Set(current);
        next.delete(activity.id);
        return next;
      });
    }
  }

  return { items, loading, pendingIds, error, toggleFavorite };
}
