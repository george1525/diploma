document.getElementById('both').classList.add('block');
document.getElementById('addPurchaseForm').style.display = 'none';
document.getElementById('purchaseHistory').style.display = 'none';
document.getElementById('analytics').style.display = 'none';
// Переменная для хранения текущего индекса редактируемой покупки
let currentEditIndex = null;
let items;
function getQR() {
    const encodedParams = new URLSearchParams();
    encodedParams.append("qrurl", "https://george1525.github.io/diploma/check1.png");
    encodedParams.append("token", "25740.utP6yiiuSBUhRoppn");
    
    const options = {
      method: 'POST',
      headers: {
        'content-type': 'application/x-www-form-urlencoded',
      },
      body: encodedParams
    };

    fetch('https://proverkacheka.com/api/v1/check/get', options)
      .then(response => response.json())
      .then(response => {
        console.log(response);
        if (response.data && response.data.json && response.data.json.items) {
          items = response.data.json.items.map(item => ({
            name: item.name
          }));  // Создаем новый массив с необходимыми полями

          let itemsShow = response.data.json.items.map(item => ({
            name: item.name,
            sum: item.sum
          })); 
          let itemsHtml = '<table class="b-check_table table"><thead><tr><th>№</th><th>Название</th><th>Сумма</th></tr></thead><tbody>';
          
          itemsShow.forEach((item, index) => {
            itemsHtml += `
              <tr>
                <td>${index + 1}</td>
                <td>${item.name}</td>
                <td>${(item.sum / 100).toFixed(2)}</td>
              </tr>
            `;
          });
          
          itemsHtml += '</tbody></table>';
          document.querySelector('.b-res').innerHTML = itemsHtml;

          console.log('Товары', items); // Теперь это внутри then и выполнится после присвоения items
        } else {
          console.error('Items not found in the response');
        }
      })
      .catch(err => console.error(err));
}


function showAddOptions() {
    document.getElementById('addOptions').style.display = 'block';
    document.getElementById('both').style.display = 'block';
    document.getElementById('addPurchaseForm').style.display = 'none';
    document.getElementById('addIncomeForm').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'none';
    document.getElementById('analytics').style.display = 'none';
}

function openAddPurchaseForm(type) {
    document.getElementById('both').style.display = 'block';
    if (type === 'expense') {
        document.getElementById('addPurchaseForm').style.display = 'block';
        document.getElementById('addIncomeForm').style.display = 'none';
    } else if (type === 'income') {
        document.getElementById('addIncomeForm').style.display = 'block';
        document.getElementById('addPurchaseForm').style.display = 'none';
    }
    document.getElementById('addOptions').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'none';
    document.getElementById('analytics').style.display = 'none';

    // Сбрасываем текущий индекс редактирования
    currentEditIndex = null;

    // Очищаем поля формы
    document.getElementById('productName').value = '';
    document.getElementById('productPrice').value = '';
    document.getElementById('productCategory').value = '';
    document.getElementById('incomeSource').value = '';
    document.getElementById('incomeAmount').value = '';
}

function showPurchaseHistory() {
    document.getElementById('both').style.display = 'block';
    document.getElementById('addOptions').style.display = 'none';
    document.getElementById('addPurchaseForm').style.display = 'none';
    document.getElementById('addIncomeForm').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'block';
    document.getElementById('analytics').style.display = 'none';

    // Загружаем данные из локального хранилища браузера и отображаем их в списке
    const purchaseList = document.getElementById('purchaseList');
    purchaseList.innerHTML = ''; // Очищаем список перед обновлением

    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];
    purchases.forEach((purchase, index) => {
        const listItem = document.createElement('li');
        // Отображаем информацию о покупке или доходе
        const purchaseText = document.createElement('span');
        if (purchase.type === 'expense') {
            purchaseText.textContent = `${purchase.productCategory} ${purchase.productName} ${purchase.productPrice} руб.`;
        } else if (purchase.type === 'income') {
            purchaseText.textContent = `Доход: ${purchase.incomeSource} ${purchase.incomeAmount} руб.`;
        }

        // Добавляем кнопки "Редактировать" и "Удалить"
        const editButton = document.createElement('button');
        editButton.classList.add('edit-button');
        editButton.onclick = () => editPurchase(index);

        const deleteButton = document.createElement('button');
        deleteButton.classList.add('delete-button');
        deleteButton.onclick = () => deletePurchase(index);

        // Создаем контейнер для текста и кнопок
        const buttonContainer = document.createElement('div');
        buttonContainer.appendChild(editButton);
        buttonContainer.appendChild(deleteButton);

        // Добавляем текст и контейнер с кнопками в элемент списка
        listItem.appendChild(purchaseText);
        listItem.appendChild(buttonContainer);

        // Добавляем элемент списка в purchaseList
        purchaseList.appendChild(listItem);
    });
}

function addPurchase() {
    const productName = document.getElementById('productName').value.trim();
    const productPrice = document.getElementById('productPrice').value.trim();
    const productCategory = document.getElementById('productCategory').value;
    const purchaseDate = document.getElementById('purchaseDate').value;

    // Проверяем наличие значений в полях
    if (!productName || !productPrice || !purchaseDate) {
        alert('Пожалуйста, заполните все поля');
        return;
    }

    // Проверяем, является ли productPrice числом
    if (isNaN(productPrice)) {
        alert('Пожалуйста, введите цену товара в числовом формате');
        return;
    }

    // Получаем существующие покупки из локального хранилища или создаем новый массив
    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];

    if (currentEditIndex !== null) {
        // Обновляем существующую покупку
        purchases[currentEditIndex] = {
            type: 'expense',
            productCategory,
            productName,
            productPrice,
            purchaseDate,
        };
        currentEditIndex = null; // Сбрасываем индекс редактирования
    } else {
        // Добавляем новую покупку в массив
        purchases.push({
            type: 'expense',
            productCategory,
            productName,
            productPrice,
            purchaseDate,
        });
    }

    // Сохраняем обновленный массив в локальное хранилище
    localStorage.setItem('purchases', JSON.stringify(purchases));

    // Обновляем историю покупок для отражения изменений
    showPurchaseHistory();

    // Скрываем форму и возвращаемся к истории покупок
    document.getElementById('addPurchaseForm').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'block';
}

function addIncome() {
    const incomeSource = document.getElementById('incomeSource').value;
    const incomeAmount = document.getElementById('incomeAmount').value.trim();
    const incomeDate = document.getElementById('incomeDate').value;

    // Проверяем наличие значений в полях
    if (!incomeSource || !incomeAmount || !incomeDate) {
        alert('Пожалуйста, заполните все поля');
        return;
    }

    // Проверяем, является ли incomeAmount числом
    if (isNaN(incomeAmount)) {
        alert('Пожалуйста, введите сумму дохода в числовом формате');
        return;
    }

    // Получаем существующие покупки и доходы из локального хранилища или создаем новый массив
    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];

    // Добавляем новый доход в массив
    if (currentEditIndex !== null) {
        // Обновляем существующий доход
        purchases[currentEditIndex] = {
            type: 'income',
            incomeSource,
            incomeAmount,
            incomeDate,
        };
        currentEditIndex = null; // Сбрасываем индекс редактирования
    } else {
        // Добавляем новый доход в массив
        purchases.push({
            type: 'income',
            incomeSource,
            incomeAmount,
            incomeDate,
        });
    }

    // Сохраняем обновленный массив в локальное хранилище
    localStorage.setItem('purchases', JSON.stringify(purchases));

    // Обновляем историю покупок для отражения изменений
    showPurchaseHistory();

    // Скрываем форму и возвращаемся к истории покупок
    document.getElementById('addIncomeForm').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'block';
}

function editPurchase(index) {
    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];
    const purchaseToEdit = purchases[index];

    // Сохраняем индекс редактируемой покупки
    currentEditIndex = index;

    // Отображаем форму для редактирования
    if (purchaseToEdit.type === 'expense') {
        document.getElementById('addPurchaseForm').style.display = 'block';
        document.getElementById('addIncomeForm').style.display = 'none';
        document.getElementById('productName').value = purchaseToEdit.productName;
        document.getElementById('productPrice').value = purchaseToEdit.productPrice;
        document.getElementById('productCategory').value = purchaseToEdit.productCategory;
        document.getElementById('purchaseDate').value = purchaseToEdit.purchaseDate;
    } else if (purchaseToEdit.type === 'income') {
        document.getElementById('addIncomeForm').style.display = 'block';
        document.getElementById('addPurchaseForm').style.display = 'none';
        document.getElementById('incomeSource').value = purchaseToEdit.incomeSource;
        document.getElementById('incomeAmount').value = purchaseToEdit.incomeAmount;
        document.getElementById('incomeDate').value = purchaseToEdit.incomeDate;
    }

    document.getElementById('addOptions').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'none';
    document.getElementById('analytics').style.display = 'none';
}

function deletePurchase(index) {
    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];

    // Удаляем покупку или доход по указанному индексу
    purchases.splice(index, 1);

    // Сохраняем обновленный массив в localStorage
    localStorage.setItem('purchases', JSON.stringify(purchases));

    // Обновляем историю покупок для отражения изменений
    showPurchaseHistory();
}

// Переменная для хранения текущего графика
let currentChart = null;

// Функция отображения аналитики
function showAnalytics() {
    document.getElementById('both').style.display = 'block';
    document.getElementById('addPurchaseForm').style.display = 'none';
    document.getElementById('purchaseHistory').style.display = 'none';
    document.getElementById('analytics').style.display = 'block';

    // Получаем покупки из localStorage
    const purchases = JSON.parse(localStorage.getItem('purchases')) || [];
    
    // Вычисляем общие расходы для каждой категории
    const categoryExpenses = {};
    purchases.forEach(purchase => {
        const category = purchase.productCategory;
        const price = parseFloat(purchase.productPrice);
        categoryExpenses[category] = (categoryExpenses[category] || 0) + price;
    });

    // Подготавливаем данные для круговой диаграммы
    const labels = Object.keys(categoryExpenses);
    const data = Object.values(categoryExpenses);

    // Вычисляем общие расходы
    const totalExpenses = data.reduce((total, expense) => total + expense, 0);

    // Вычисляем процент для каждой категории
    const percentages = data.map(expense => (expense / totalExpenses) * 100);

    // Форматируем проценты с двумя знаками после запятой
    const formattedPercentages = percentages.map(percent => percent.toFixed(2));

    // Проверяем, существует ли текущий график и уничтожаем его, если он существует
    if (currentChart) {
        currentChart.destroy();
    }

    // Создаем круговую диаграмму
    const ctx = document.getElementById('pieChart').getContext('2d');
    currentChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: formattedPercentages,
                backgroundColor: [
                    'rgba(255, 99, 132, 0.7)',
                    'rgba(54, 162, 235, 0.7)',
                    'rgba(255, 206, 86, 0.7)',
                    'rgba(75, 192, 192, 0.7)',
                    'rgba(153, 102, 255, 0.7)',
                ],
            }],
        },
        options: {
            plugins: {
                legend: {
                    labels: {
                        font: {
                            size: 16,   // Размер шрифта
                            family: 'Arial', // Семейство шрифта
                            style: 'normal', // Стиль шрифта (normal, italic, oblique)
                            weight: '500', // Толщина шрифта (medium)
                        }
                    }
                }
            }
        }
    });
}

function changeLabel() {
    label = document.getElementById('whatSumLabel');
    input = document.getElementById('whatSum');
    label.innerHTML = input.value + ' руб.';
    startSum = input.value;
    document.getElementById('both').classList.remove('block');
    document.getElementById('both').classList.add('hidden');
    document.getElementById('whatSumWindow').style.display = 'none';
}