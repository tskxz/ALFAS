import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getGenders, getSchoolyears } from "../services/catalogs";
import { getUserProfile, updateUserProfile } from "../services/profile";

const EMPTY_PROFILE = {
  name: "",
  email: "",
  birth_date: "",
  gender: { id: "", name: "" },
  schoolyear: { id: "", name: "" },
};

function getProfileForm(profile) {
  return {
    name: profile.name || "",
    gender_id: String(profile.gender?.id || ""),
    schoolyear_id: String(profile.schoolyear?.id || ""),
  };
}

export function useProfile() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState(EMPTY_PROFILE);
  const [schoolyears, setSchoolyears] = useState([]);
  const [genders, setGenders] = useState([]);
  const [form, setForm] = useState({ name: "", gender_id: "", schoolyear_id: "" });
  const [loading, setLoading] = useState(true);
  const [catalogsLoading, setCatalogsLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const token = sessionStorage.getItem("access_token");

  useEffect(() => {
    if (!token) {
      navigate("/login", { replace: true, state: { from: "/perfil" } });
      return undefined;
    }

    let active = true;

    async function loadProfile() {
      setLoading(true);
      try {
        const loadedProfile = await getUserProfile(token);
        if (!active) return;

        setProfile(loadedProfile);
        setForm(getProfileForm(loadedProfile));
        setCatalogsLoading(true);

        const catalogResults = await Promise.allSettled([
          getSchoolyears(),
          getGenders(),
        ]);
        if (!active) return;

        setCatalogsLoading(false);
        const [yearsResult, gendersResult] = catalogResults;
        if (yearsResult.status === "fulfilled" && Array.isArray(yearsResult.value)) {
          setSchoolyears(yearsResult.value);
        }
        if (gendersResult.status === "fulfilled" && Array.isArray(gendersResult.value)) {
          setGenders(gendersResult.value);
        }

        const catalogError = catalogResults.find((result) => result.status === "rejected");
        if (catalogError) {
          setFeedback({
            type: "error",
            text: `O perfil foi carregado, mas não foi possível carregar as opções de edição: ${catalogError.reason.message}`,
          });
        }
      } catch (error) {
        if (!active) return;
        if (error.status === 401 || /token|autentica|autoriz/i.test(error.message)) {
          sessionStorage.removeItem("access_token");
          navigate("/login", { replace: true, state: { from: "/perfil" } });
        } else {
          setFeedback({ type: "error", text: error.message });
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadProfile();
    return () => {
      active = false;
    };
  }, [navigate, token]);

  function handleChange(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
    setFeedback(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFeedback(null);

    const name = form.name.trim();
    if (name.length < 2 || name.length > 255) {
      setFeedback({ type: "error", text: "O nome deve ter entre 2 e 255 caracteres." });
      return;
    }
    if (!form.gender_id || !form.schoolyear_id) {
      setFeedback({ type: "error", text: "Selecione o género e o ano de escolaridade." });
      return;
    }

    setSaving(true);
    try {
      const updatedProfile = await updateUserProfile(token, {
        name,
        gender_id: Number(form.gender_id),
        schoolyear_id: Number(form.schoolyear_id),
      });
      setProfile(updatedProfile);
      setForm(getProfileForm(updatedProfile));
      setFeedback({ type: "success", text: "Os teus dados foram atualizados com sucesso." });
    } catch (error) {
      if (error.status === 401) {
        sessionStorage.removeItem("access_token");
        navigate("/login", {
          replace: true,
          state: { from: "/perfil" },
        });
        return;
      }

      setFeedback({ type: "error", text: error.message });
    } finally {
      setSaving(false);
    }
  }

  return {
    profile,
    schoolyears,
    genders,
    form,
    loading,
    catalogsLoading,
    saving,
    feedback,
    handleChange,
    handleSubmit,
  };
}
