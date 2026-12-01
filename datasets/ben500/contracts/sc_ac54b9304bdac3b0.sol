 
pragma solidity ^0.8.0;

 
 
contract PropertyRegistry {
     
    mapping(uint256 => address) public propertyOwners;

     
     
    function registerProperty(uint256 propertyId) external {
        require(propertyOwners[propertyId] == address(0), "Property already registered");
        propertyOwners[propertyId] = msg.sender;
    }

     
     
     
    function getPropertyOwner(uint256 propertyId) external view returns (address) {
        return propertyOwners[propertyId];
    }
}