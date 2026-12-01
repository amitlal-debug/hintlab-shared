 
pragma solidity ^0.8.0;

contract ApartmentRental {
    struct Apartment {
        uint256 apartmentId;
        string addressDetails;
        uint256 rent;
        address landlord;
    }

    mapping(uint256 => Apartment) public apartments;

    function listApartment(uint256 apartmentId, string memory addressDetails, uint256 rent) external {
        apartments[apartmentId] = Apartment(apartmentId, addressDetails, rent, msg.sender);  
    }
}