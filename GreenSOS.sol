pragma solidity >= 0.8.11 <= 0.8.11;
pragma experimental ABIEncoderV2;
//GreenSOS solidity code
contract GreenSOS {

    uint public donorCount = 0; 
    mapping(uint => donor) public donorList; 
     struct donor
     {
       string donor_name;
       string amount;
       string donate_date;       
     }
 
   // events 
   event donorCreated(uint indexed _donorId);

  
   //function  to save donor details
   function createDonation(string memory dname, string memory amt,string memory dd) public {
      donorList[donorCount] = donor(dname, amt, dd);
      emit donorCreated(donorCount);
      donorCount++;
    }

     //get donation count
    function getDonationCount()  public view returns (uint) {
          return donorCount;
    }    

    function getDonorName(uint i) public view returns (string memory) {
        donor memory s = donorList[i];
	return s.donor_name;
    }

    function getAmount(uint i) public view returns (string memory) {
        donor memory s = donorList[i];
	return s.amount;
    }

    function getDonateDate(uint i) public view returns (string memory) {
        donor memory s =donorList[i];
	return s.donate_date;
    }

    uint public shelterCount = 0; 
    mapping(uint => shelter) public shelterList; 
     struct shelter
     {
       string shelter_name;
       string shelter_address;
       string available_beds;  
       string ngo_score;
     }
 
   // events 
   event shelterCreated(uint indexed _shelterId);

  
   //function  to save shelter details
   function createShelter(string memory sname, string memory sa,string memory ab, string memory score) public {
      shelterList[shelterCount] = shelter(sname, sa, ab, score);
      emit shelterCreated(donorCount);
      shelterCount++;
    }

     //get shelter count
    function getShelterCount()  public view returns (uint) {
          return shelterCount;
    }    

    function getShelterName(uint i) public view returns (string memory) {
        shelter memory s = shelterList[i];
	return s.shelter_name;
    }

    function getShelterAddress(uint i) public view returns (string memory) {
        shelter memory s = shelterList[i];
	return s.shelter_address;
    }

    function getBeds(uint i) public view returns (string memory) {
        shelter memory s =shelterList[i];
	return s.available_beds;
    }

    function getScore(uint i) public view returns (string memory) {
        shelter memory s =shelterList[i];
	return s.ngo_score;
    }

    uint public panicCount = 0; 
    mapping(uint => panic) public panicList; 
     struct panic
     {
       string survivor_name;
       string location;
       string panic_report;  
       string status;
       string panic_date;
     }
 
   // events 
   event panicCreated(uint indexed _panicId);

  
   //function  to save panic details
   function createPanic(string memory sname, string memory loc,string memory pr, string memory st, string memory pd) public {
      panicList[panicCount] = panic(sname, loc, pr, st, pd);
      emit panicCreated(panicCount);
      panicCount++;
    }

     //get panic count
    function getPanicCount()  public view returns (uint) {
          return panicCount;
    }    

    function updateStatus(uint i, string memory value) public { 
      panicList[i].status = value;
   }

    function getSurvivorName(uint i) public view returns (string memory) {
        panic memory s = panicList[i];
	return s.survivor_name;
    }

    function getLocation(uint i) public view returns (string memory) {
        panic memory s = panicList[i];
	return s.location;
    }

    function getPanicReport(uint i) public view returns (string memory) {
        panic memory s =panicList[i];
	return s.panic_report;
    }

    function getStatus(uint i) public view returns (string memory) {
        panic memory s =panicList[i];
	return s.status;
    }

    function getPanicDate(uint i) public view returns (string memory) {
        panic memory s =panicList[i];
	return s.panic_date;
    }
    

    uint public userCount = 0; 
    mapping(uint => user) public userList; 
     struct user
     {
       string username;
       string password;
       string phone;      
       string user_type;
     }
 
   // events
 
   event userCreated(uint indexed _userId);
 
  function createUser(string memory _username, string memory _password, string memory _phone, string memory ut) public {
      userList[userCount] = user(_username, _password, _phone, ut);
      emit userCreated(userCount);
      userCount++;
    }

    //get user count
    function getUserCount()  public view returns (uint) {
          return  userCount;
    }

    function getUsername(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.username;
    }

    function getPassword(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.password;
    }

    function getUserType(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.user_type;
    }   

    
    function getPhone(uint i) public view returns (string memory) {
        user memory usr = userList[i];
	return usr.phone;
    }   
            
}