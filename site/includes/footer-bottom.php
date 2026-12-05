<script src="js/global.js"></script>

<script src="js/consulationform.js"></script>

<script src="js/consulation-form.js"></script>

<script src="js/consulationdata.js"></script>



<script>
document.querySelectorAll('.faq-question').forEach(button => {
    button.addEventListener('click', () => {
        const faqItem = button.parentElement;
        const isActive = faqItem.classList.contains('active');
        
        // Close all other active items
        document.querySelectorAll('.faq-item').forEach(item => {
            item.classList.remove('active');
            item.querySelector('.faq-icon').textContent = '+';
        });

        // Toggle current item
        if (!isActive) {
            faqItem.classList.add('active');
            button.querySelector('.faq-icon').textContent = '−';
        }
    });
});
</script>