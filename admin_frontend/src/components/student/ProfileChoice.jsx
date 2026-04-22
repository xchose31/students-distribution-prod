// admin_frontend/src/components/student/ProfileChoice.jsx
import React, { useState, useEffect } from 'react';
import api from '../../services/api';

function ProfileChoice() {
  const [profiles, setProfiles] = useState([]);
  const [selectionOpen, setSelectionOpen] = useState(false);
  const [firstChoice, setFirstChoice] = useState('');
  const [secondChoice, setSecondChoice] = useState('');
  const [thirdChoice, setThirdChoice] = useState('');
  const [savedChoices, setSavedChoices] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const profilesRes = await api.get('/profiles');
      setProfiles(profilesRes.data.profiles);
      setSelectionOpen(profilesRes.data.selection_open);

      const profileRes = await api.get('/profile');  // ← Используем /profile вместо /profile-choice

if (profileRes.data.profile_choices) {
  const choices = profileRes.data.profile_choices;
  setSavedChoices({
    first_choice: choices?.first_choice,
    second_choice: choices?.second_choice,
    third_choice: choices?.third_choice
  });
  setFirstChoice(choices?.first_choice?.id || '');
  setSecondChoice(choices?.second_choice?.id || '');
  setThirdChoice(choices?.third_choice?.id || '');
}
    } catch (err) {
      setError('Ошибка загрузки данных');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!selectionOpen) {
      setError('Выбор профилей закрыт');
      return;
    }

    // 🔧 ПРОВЕРКА: Все 3 приоритета обязательны
    if (!firstChoice) {
      setError('Выберите первый приоритет');
      return;
    }

    if (!secondChoice) {
      setError('Выберите второй приоритет');
      return;
    }

    if (!thirdChoice) {
      setError('Выберите третий приоритет');
      return;
    }

    // Проверка на дубликаты удалена - профили могут повторяться

    try {
      await api.put('/profile-choice', {
        first_choice_id: parseInt(firstChoice),
        second_choice_id: parseInt(secondChoice),
        third_choice_id: parseInt(thirdChoice)
      });
      setSuccess('Выбор сохранён!');
      loadData();
      setTimeout(() => setSuccess(''), 3000);
    } catch (err) {
      setError(err.response?.data?.error || 'Ошибка сохранения');
      setTimeout(() => setError(''), 3000);
    }
  };

  // 🔧 Компонент для отображения экзаменов профиля
  const ProfileExams = ({ profile }) => {
    if (!profile?.required_exams?.length) {
      return (
        <small className="text-muted ms-4">
          <i className="bi bi-info-circle me-1"></i>
          Экзамены не указаны
        </small>
      );
    }

    return (
      <div className="ms-4 mt-2">
        <small className="text-muted d-block mb-2">
          <i className="bi bi-journal-check me-1"></i>
          Требуемые экзамены:
        </small>
        <div className="d-flex flex-wrap gap-2">
          {profile.required_exams.map((exam) => (
            <span
              key={exam.id}
              className="badge bg-light text-dark border"
              title={exam.name}
            >
              {exam.name}
            </span>
          ))}
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="loading-spinner">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Загрузка...</span>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-4">
        <h2>Выбор профиля</h2>
        <p className="text-muted">Выберите 3 профиля для поступления в 10 класс</p>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      <div className="card mb-4">
        <div className="card-header">
          <h5 className="mb-0">Статус приёма</h5>
        </div>
        <div className="card-body">
          <span className={`status-badge ${selectionOpen ? 'open' : 'closed'}`}>
            {selectionOpen ? '✅ Приём открыт' : '❌ Приём закрыт'}
          </span>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">
          <h5 className="mb-0">Ваш выбор</h5>
        </div>
        <div className="card-body">
          <div className="alert alert-info mb-3">
            <i className="bi bi-info-circle me-2"></i>
            <strong>Внимание:</strong> Необходимо выбрать 3 профиля для поступления в 10 класс. Приоритеты могут совпадать.
          </div>

          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label">
                <span className="badge bg-primary me-2">1</span>
                Первый приоритет *
              </label>
              <select
                className="form-select"
                value={firstChoice}
                onChange={(e) => setFirstChoice(e.target.value)}
                disabled={!selectionOpen}
                required
              >
                <option value="">Выберите профиль</option>
                {profiles.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label">
                <span className="badge bg-secondary me-2">2</span>
                Второй приоритет *
              </label>
              <select
                className="form-select"
                value={secondChoice}
                onChange={(e) => setSecondChoice(e.target.value)}
                disabled={!selectionOpen}
                required
              >
                <option value="">Выберите профиль</option>
                {profiles.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label">
                <span className="badge bg-secondary me-2">3</span>
                Третий приоритет *
              </label>
              <select
                className="form-select"
                value={thirdChoice}
                onChange={(e) => setThirdChoice(e.target.value)}
                disabled={!selectionOpen}
                required
              >
                <option value="">Выберите профиль</option>
                {profiles.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              disabled={!selectionOpen}
            >
              Сохранить выбор
            </button>
          </form>
        </div>
      </div>

      {/* 🔧 Отображение текущего выбора с экзаменами */}
      {savedChoices && (
        <div className="card">
          <div className="card-header">
            <h5 className="mb-0">
              <i className="bi bi-list-check me-2"></i>
              Текущий выбор
            </h5>
          </div>
          <div className="card-body">
            {['first_choice', 'second_choice', 'third_choice'].map((choiceKey, index) => {
              const choice = savedChoices[choiceKey];
              if (!choice) return null;

              const priorityLabels = {
                first_choice: { badge: 'bg-primary', text: 'Первый приоритет' },
                second_choice: { badge: 'bg-secondary', text: 'Второй приоритет' },
                third_choice: { badge: 'bg-secondary', text: 'Третий приоритет' }
              };

              const { badge, text } = priorityLabels[choiceKey];

              return (
                <div key={choiceKey} className="mb-3 pb-3 border-bottom last-border-0">
                  <div className="d-flex align-items-center mb-2">
                    <span className={`badge ${badge} me-2`}>{index + 1}</span>
                    <h6 className="mb-0 fw-bold">{choice.name}</h6>
                  </div>

                  {/* 🔧 Отображение требуемых экзаменов */}
                  <ProfileExams profile={choice} />
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default ProfileChoice;