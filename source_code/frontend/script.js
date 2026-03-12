function uploadImage() {
    const input = document.getElementById('imageInput');
    const file = input.files[0];

    if (!file) {
        alert("Bạn chưa chọn ảnh!");
        return;
    }

    const formData = new FormData();
    formData.append('image', file);

    // Hiển thị ảnh gốc ngay lập tức
    document.getElementById('original').src = URL.createObjectURL(file);

    fetch('http://127.0.0.1:5000/process', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('spatial').src =
            'data:image/png;base64,' + data.spatial;

        document.getElementById('frequency').src =
            'data:image/png;base64,' + data.frequency;
    });
}