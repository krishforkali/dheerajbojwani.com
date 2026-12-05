 <div class="footer">
 <div class="innerfooter">
 
 
 </div>
 </div>
 <!-- back to top *-->
<a href="#" class="back-to-top">Back to Top</a>
<script async src="https://www.googletagmanager.com/gtag/js?id=UA-28692928-1"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'UA-28692928-1');
    
			jQuery(document).ready(function() {
				var offset = 220;
				var duration = 500;
				jQuery(window).scroll(function() {
					if (jQuery(this).scrollTop() > offset) {
						jQuery('.back-to-top').fadeIn(duration);
					} else {
						jQuery('.back-to-top').fadeOut(duration);
					}
				});
				
				jQuery('.back-to-top').click(function(event) {
					event.preventDefault();
					jQuery('html, body').animate({scrollTop: 0}, duration);
					return false;
				})
			});
		</script>
<!-- mobile body content here -->
<!-- back to home page button here -->
<div class="backtohome">
<a href="../index.html" class="linkforhome"></a>
</div>
<!-- ends here backto home buttons -->
</body>
</html>