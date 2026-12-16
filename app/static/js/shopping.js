(() => {
    const list = document.getElementById('shopping-items');
    const form = document.getElementById('shopping-add-form');
    const name = document.getElementById('shopping-item');
    const qty = document.getElementById('shopping-quantity');
    const status = document.getElementById('shopping-status');

    const getLanguage = () => {
        return (
            localStorage.getItem('qoot_language') ||
            localStorage.getItem('nutribot_language') ||
            'ar'
        ) === 'en' ? 'en' : 'ar';
    };

    const messages = {
        ar: {
            empty: 'لا توجد عناصر بعد أضف أول عنصر إلى قائمتك',
            edit: 'تعديل',
            delete: 'حذف',
            editName: 'عدل اسم العنصر:',
            quantity: 'الكمية (اختياري):',
            saving: 'جارٍ الحفظ...',
            added: 'تمت إضافة العنصر',
            saveError: 'تعذر الحفظ',
            loadError: 'تعذر تحميل القائمة',
            confirmDelete: 'هل تريد حذف هذا العنصر؟'
        },
        en: {
            empty: 'No items yet. Add your first item to the list.',
            edit: 'Edit',
            delete: 'Delete',
            editName: 'Edit item name:',
            quantity: 'Quantity (optional):',
            saving: 'Saving...',
            added: 'Item added successfully',
            saveError: 'Unable to save',
            loadError: 'Unable to load the list',
            confirmDelete: 'Are you sure you want to delete this item?'
        }
    };

    function t(key) {
        return messages[getLanguage()][key];
    }

    async function load() {
        const response = await fetch('/api/grocery');
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || t('loadError'));
        }

        list.innerHTML = '';

        if (!Array.isArray(data.items) || !data.items.length) {
            const li = document.createElement('li');
            li.className = 'qoot-shopping-empty';
            li.textContent = t('empty');
            list.append(li);
            return;
        }

        data.items.forEach(item => {
            const li = document.createElement('li');
            li.className = 'qoot-shopping-item';

            const label = document.createElement('label');
            const checkbox = document.createElement('input');

            checkbox.type = 'checkbox';
            checkbox.checked = !!item.is_checked;

            checkbox.addEventListener('change', async () => {
                const response = await fetch(`/api/grocery/${item.id}`, {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        is_checked: checkbox.checked
                    })
                });

                if (response.ok) {
                    load();
                }
            });

            const span = document.createElement('span');

            const itemName = String(item.item_name || '').trim();
            const quantity = String(item.quantity || '').trim();

            span.textContent = quantity
                ? `${itemName} · ${quantity}`
                : itemName;

            if (item.is_checked) {
                span.classList.add('is-checked');
            }

            label.append(checkbox, span);

            const edit = document.createElement('button');
            edit.type = 'button';
            edit.textContent = t('edit');

            edit.addEventListener('click', async () => {
                const next = prompt(t('editName'), itemName);

                if (next === null || !next.trim()) return;

                const newQuantity = prompt(
                    t('quantity'),
                    quantity
                );

                if (newQuantity === null) return;

                const response = await fetch(`/api/grocery/${item.id}`, {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        item_name: next.trim(),
                        quantity: newQuantity.trim()
                    })
                });

                if (response.ok) {
                    load();
                }
            });

            const del = document.createElement('button');
            del.type = 'button';
            del.textContent = t('delete');

            del.addEventListener('click', async () => {
                if (!confirm(t('confirmDelete'))) return;

                const response = await fetch(`/api/grocery/${item.id}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    load();
                }
            });

            li.append(label, edit, del);
            list.append(li);
        });
    }

    form.addEventListener('submit', async event => {
        event.preventDefault();

        const item = name.value.trim();

        if (!item) return;

        status.textContent = t('saving');

        const response = await fetch('/api/grocery', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                item_name: item,
                quantity: qty.value.trim()
            })
        });

        const data = await response.json();

        if (!response.ok) {
            status.textContent = data.error || t('saveError');
            return;
        }

        name.value = '';
        qty.value = '';

        status.textContent = t('added');

        await load();
    });

    // Update the list language when the page language changes
    window.addEventListener('storage', event => {
        if (
            event.key === 'qoot_language' ||
            event.key === 'nutribot_language'
        ) {
            load();
        }
    });

    // Update dynamic buttons and messages when language is toggled
    document.getElementById('shopping-language-toggle')
        ?.addEventListener('click', () => {
            setTimeout(() => {
                load();
            }, 0);
        });

    load().catch(error => {
        status.textContent = error.message;
    });
})();