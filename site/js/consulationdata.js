function validateConsultantForm(){ 

  	var name 	= document.formname.name.value;
	var email 	= document.formname.email.value;
	var age 	= document.formname.age.value;	
	var country = document.formname.country.value;
	var mobile 	= document.formname.mobile.value;
	var message = document.formname.message.value;
    var page    = document.formname.page.value;

            
   var data = $('#formname').serialize();
   // alert(data);
          

	
	jQuery("#consultantResponseData").html('<img src="/images/loader.gif" width="20" height="20" alt="loader">');	
	$.post("/includes/consulation-form-submit.php", {name:name, email:email, age:age, country:country, mobile:mobile, message:message, page:page, g_response: grecaptcha.getResponse(0)},
	function(data, status){
		if(data == 'Message sent!'){
			jQuery("#consultantFormData").hide();
			jQuery("#consultantSuccessMessageData").show();
		}
		jQuery("#consultantResponseData").html(data);
	});	
	return false;
}