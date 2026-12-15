import { useState, useEffect } from 'react';
import api from '../services/api';
import { Save, User, Quote, Edit, X } from 'lucide-react';
import toast from 'react-hot-toast';
import './Profile.css';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:5000';

// Bersihkan URL + prepend API_BASE untuk path relatif
const getImageUrl = (url) => {
    if (!url) return '';
    let cleanUrl = url;
    if (cleanUrl.includes('localhost:5000')) cleanUrl = cleanUrl.split('localhost:5000')[1];
    if (cleanUrl.startsWith('/api/uploads')) cleanUrl = cleanUrl.replace('/api/uploads', '/uploads');
    if (
        !cleanUrl.startsWith('/') &&
        !cleanUrl.startsWith('http') &&
        !cleanUrl.startsWith('data:') &&
        !cleanUrl.startsWith('blob:')
    ) {
        cleanUrl = '/' + cleanUrl;
    }
    // Path relatif → tambahkan API_BASE. URL absolut (http/data/blob) → biarkan.
    if (cleanUrl.startsWith('/')) return `${API_BASE}${cleanUrl}`;
    return cleanUrl;
};

const getDefaultAvatar = (name) =>
    `https://ui-avatars.com/api/?name=${encodeURIComponent(name || 'User')}`;

export default function Profile() {
    const [profile, setProfile] = useState({ name: '', motto: '', photo_url: '' });
    const [photo, setPhoto] = useState(null);
    const [preview, setPreview] = useState('');
    const [loading, setLoading] = useState(true);

    // State mode edit
    const [isEditing, setIsEditing] = useState(false);

    useEffect(() => {
        api.get('/profile').then((res) => {
            setProfile(res.data);
            setPreview(
                res.data.photo_url
                    ? getImageUrl(res.data.photo_url)
                    : getDefaultAvatar(res.data.name)
            );
            setLoading(false);
        });
    }, []);

    const handlePhotoChange = (e) => {
        const file = e.target.files?.[0];
        if (file) {
            setPhoto(file);
            setPreview(URL.createObjectURL(file));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        const loadingToast = toast.loading('Menyimpan profil...');

        const formData = new FormData();
        formData.append('name', profile.name);
        formData.append('motto', profile.motto);
        if (photo) formData.append('photo', photo);

        try {
            const response = await api.put('/profile', formData);
            toast.success('Profil berhasil diperbarui!', { id: loadingToast });

            localStorage.setItem('name', profile.name);
            if (response.data?.photo_url) {
                localStorage.setItem('photo_url', response.data.photo_url);
                setPreview(getImageUrl(response.data.photo_url));
            }

            setIsEditing(false);
            setPhoto(null);

            // Refresh agar sidebar ikut update
            setTimeout(() => window.location.reload(), 1000);
        } catch (error) {
            toast.error(
                error.response?.data?.message || 'Gagal update profil',
                { id: loadingToast }
            );
        }
    };

    const handleCancel = () => {
        setIsEditing(false);
        setPhoto(null);
        setPreview(
            profile.photo_url
                ? getImageUrl(profile.photo_url)
                : getDefaultAvatar(profile.name)
        );
    };

    if (loading) return <p>Memuat profil...</p>;

    return (
        <div className="profile-page">
            <div className="profile-header-row">
                <h1>Pengaturan Profil</h1>
                {!isEditing && (
                    <button className="btn-edit-mode" onClick={() => setIsEditing(true)}>
                        <Edit size={16} /> Edit Profil
                    </button>
                )}
            </div>

            <div className={`profile-card ${isEditing ? 'is-editing' : 'is-readonly'}`}>
                <div className="profile-avatar-section">
                    <img src={preview} alt="Profile" className="profile-avatar" />
                    {isEditing && (
                        <label className="btn-upload">
                            Ganti Foto
                            <input
                                type="file"
                                accept="image/*"
                                onChange={handlePhotoChange}
                                hidden
                            />
                        </label>
                    )}
                </div>

                <form onSubmit={handleSubmit} className="profile-form">
                    <div className="form-group">
                        <label><User size={16} /> Nama Lengkap</label>
                        <input
                            type="text"
                            value={profile.name}
                            onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                            required
                            disabled={!isEditing}
                        />
                    </div>
                    <div className="form-group">
                        <label><Quote size={16} /> Moto Hidup / Bio</label>
                        <input
                            type="text"
                            placeholder="Tulis moto hidupmu..."
                            value={profile.motto || ''}
                            onChange={(e) => setProfile({ ...profile, motto: e.target.value })}
                            disabled={!isEditing}
                        />
                    </div>

                    {isEditing && (
                        <div className="profile-actions">
                            <button
                                type="button"
                                className="btn-secondary"
                                onClick={handleCancel}
                            >
                                <X size={18} /> Batal
                            </button>
                            <button type="submit" className="btn-primary">
                                <Save size={18} /> Simpan Perubahan
                            </button>
                        </div>
                    )}
                </form>
            </div>
        </div>
    );
}