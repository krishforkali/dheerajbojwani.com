
function validateForm(){
var a=document.forms["formname"]["name"].value;
var b=document.forms["formname"]["email"].value;
var c=document.forms["formname"]["age"].value;
var d=document.forms["formname"]["mobile"].value;
var e=document.forms["formname"]["country"].value;
var f=document.forms["formname"]["message"].value;  
if(a=="" || a==null )
{
alert("Name Can not Be Blank");
document.formname.name.focus();
return false;
}

if(b=="" || b==null)
{
alert("Email Address Can not be Blank");
return false;
}
else
{
var atpos=b.indexOf("@");
var dotpos=b.lastIndexOf(".");
if (atpos<1 || dotpos<atpos+2 || dotpos+2>=b.length)
  {
  alert("Invalid E-mail Address Please Re-Enter");
  document.formname.email.focus();
  return false;
  }
  }
    
  if(c=="" || c==null || c <= 1 || c >= 100)
{
alert("Please Enter Your Correct Age");
document.formname.age.focus();
return false;
}
 else if(isNaN(c)){alert("Enter Valid Age");
document.formname.age.focus();
return false;}
    
  if(d=="" || d==null)  
{
alert("Phone No Can not Be Blank ");
document.formname.mobile.focus();
return false;
}
 else if(isNaN(d)){alert("Enter Valid Mobile number and max length 12 digit");
document.formname.mobile.focus();
return false;}
else if(d.length <= 9 || d.length >= 15){
 alert("Enter Valid Mobile number and Min length 10 digit Or Max length 15 digit");
document.formname.mobile.focus();
return false;   
    
}
    
if( document.formname.country.value == "-1" )
    {
      alert( "Please Select Your Country!" );
      return false;
    }	    
   if(f=="" || f==null || f.trim() == "")
{
alert("Enquiry Can not Be Blank");
document.formname.message.focus();
return false;
}


return true;    
    
}
function validateForm1(){
var a=document.forms["formname1"]["name"].value;
var b=document.forms["formname1"]["email"].value;
var c=document.forms["formname1"]["age"].value;
var d=document.forms["formname1"]["mobile"].value;
var e=document.forms["formname1"]["country"].value;
var f=document.forms["formname1"]["message"].value;  
var g=document.forms["formname1"]["surgeon"].value;     
if(a=="" || a==null )
{
alert("Name Can not Be Blank");
document.formname1.name.focus();
return false;
}

if(b=="" || b==null)
{
alert("Email Address Can not be Blank");
return false;
}
else
{
var atpos=b.indexOf("@");
var dotpos=b.lastIndexOf(".");
if (atpos<1 || dotpos<atpos+2 || dotpos+2>=b.length)
  {
  alert("Invalid E-mail Address Please Re-Enter");
  document.formname1.email.focus();
  return false;
  }
  }
    
  if(c=="" || c==null || c <= 1 || c >= 100)
{
alert("Please Enter Your Correct Age  ");
document.formname1.age.focus();
return false;
}
 else if(isNaN(c)){alert("Enter Valid Age");
document.formname1.age.focus();
return false;}
    
  if(d=="" || d==null)  
{
alert("Phone No Can not Be Blank ");
document.formname1.mobile.focus();
return false;
}
 else if(isNaN(d)){alert("Enter Valid Mobile number and max length 12 digit");
document.formname1.mobile.focus();
return false;}
else if(d.length <= 9 || d.length >= 15){
 alert("Enter Valid Mobile number and Min length 10 digit Or Max length 15 digit");
document.formname1.mobile.focus();
return false;   
    
}
    
if( document.formname1.country.value == "-1" )
    {
      alert( "Please Select Your Country!" );
      return false;
    }	    
   if(f=="" || f==null || f.trim() == "")
{
alert("Enquiry Can not Be Blank");
document.formname1.message.focus();
return false;
}
if( document.formname1.surgeon.value == "-1" )
    {
      alert( "Please Select Your Surgeon!" );
      return false;
    }	    
   if(g=="" || g==null || g.trim() == "")
{
alert("Enquiry Can not Be Blank");
document.formname1.message.focus();
return false;
}


return true;    
    
}
function validateForm2(){
var a=document.forms["formname2"]["name"].value;
var b=document.forms["formname2"]["email"].value;
var c=document.forms["formname2"]["age"].value;
var d=document.forms["formname2"]["mobile"].value;
var e=document.forms["formname2"]["country"].value;
var f=document.forms["formname2"]["message"].value;  
var g=document.forms["formname2"]["surgeon"].value;     
if(a=="" || a==null )
{
alert("Name Can not Be Blank");
document.formname2.name.focus();
return false;
}

if(b=="" || b==null)
{
alert("Email Address Can not be Blank");
return false;
}
else
{
var atpos=b.indexOf("@");
var dotpos=b.lastIndexOf(".");
if (atpos<1 || dotpos<atpos+2 || dotpos+2>=b.length)
  {
  alert("Invalid E-mail Address Please Re-Enter");
  document.formname2.email.focus();
  return false;
  }
  }
    
  if(c=="" || c==null || c <= 1 || c >= 100)
{
alert("Please Enter Your Correct Age  ");
document.formname2.age.focus();
return false;
}
 else if(isNaN(c)){alert("Enter Valid Age");
document.formname2.age.focus();
return false;}
    
  if(d=="" || d==null)  
{
alert("Phone No Can not Be Blank ");
document.formname2.mobile.focus();
return false;
}
 else if(isNaN(d)){alert("Enter Valid Mobile number and max length 12 digit");
document.formname2.mobile.focus();
return false;}
else if(d.length <= 9 || d.length >= 15){
 alert("Enter Valid Mobile number and Min length 10 digit Or Max length 15 digit");
document.formname2.mobile.focus();
return false;   
    
}
    
if( document.formname2.country.value == "-1" )
    {
      alert( "Please Select Your Country!" );
      return false;
    }	    
   if(f=="" || f==null || f.trim() == "")
{
alert("Enquiry Can not Be Blank");
document.formname2.message.focus();
return false;
}
if( document.formname2.surgeon.value == "-1" )
    {
      alert( "Please Select Your Hospital!" );
      return false;
    }	    
   if(g=="" || g==null || g.trim() == "")
{
alert("Enquiry Can not Be Blank");
document.formname2.message.focus();
return false;
}


return true;    
    
}