function validateForm(){
	var name 	= document.formname.name.value;
	var email 	= document.formname.email.value;
	var age 	= document.formname.age.value;
	var mobile 	= document.formname.mobile.value;
	var country = document.formname.country.value;
	var message = document.formname.message.value;
	var pageurl = document.formname.page.value;
	
	jQuery("#response").html('<img src="/images/loader.gif" width="20" height="20" alt="loader">');	
	$.post("/includes/consulation-form-submit.php", { name: name, email: email, age: age, mobile: mobile, country: country, message: message, pageurl: pageurl, g_response: grecaptcha.getResponse(0) },
	function(data, status){
		if(data == 'Message sent!'){
			jQuery("#enquiryForm").hide();
			jQuery("#successMessage").show();
		}
		jQuery("#response").html(data);
	});	
	return false;
}

function validateContactForm(){
	var name 	= document.myform.name.value;
	var sex 	= document.myform.sex.value;
	var age 	= document.myform.age.value;
	var email 	= document.myform.email.value;
	var address = document.myform.address.value;
	var city 	= document.myform.city.value;
	var country = document.myform.country.value;
	var phone 	= document.myform.phone.value;
	var mobile 	= document.myform.mobile.value;
	var message = document.myform.enquiry.value;
	var hospitalsurgeon = document.myform.hospitalsurgeon.value;
	var personal = document.myform.personal.value;
	
	jQuery("#contactResponse").html('<img src="/images/loader.gif" width="20" height="20" alt="loader">');	
	$.post("/includes/contact-form-submit.php", { name: name, sex: sex, age: age, email: email, address: address, city: city, country: country, phone: phone, mobile: mobile, message: message, hospitalsurgeon: hospitalsurgeon, personal: personal, g_response: grecaptcha.getResponse(1) },
	function(data, status){
		if(data == 'Message sent!'){
			jQuery("#contactForm").hide();
			jQuery("#contactSuccessMessage").show();
		}
		jQuery("#contactResponse").html(data);
	});	
	return false;
}

function validateContactHospitalForm(){
	var hospital 	= document.myform.hospital.value;
	var name 	= document.myform.name.value;
	var age 	= document.myform.age.value;
	var email 	= document.myform.email.value;
	var country = document.myform.country.value;
	var mobile 	= document.myform.mobile.value;
	var message = document.myform.enquiry.value;
	var pageurl = document.formname.page.value;

	jQuery("#contactResponseHospital").html('<img src="/images/loader.gif" width="20" height="20" alt="loader">');	
	$.post("/includes/contact-form-submit-pop-hospital.php", { hospital: hospital, name: name, age: age, email: email, country: country, mobile: mobile, message: message, pageurl: pageurl, g_response: grecaptcha.getResponse(1) },
	function(data, status){
		if(data == 'Message sent!'){
			jQuery("#contactFormHead").hide();
			jQuery("#contactForm").hide();
			jQuery("#contactSuccessMessage").show();
		}
		jQuery("#contactResponseHospital").html(data);
	});	
	return false;
}