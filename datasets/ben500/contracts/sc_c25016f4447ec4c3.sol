 
pragma solidity ^0.8.0;

 
 
contract UniqueBidRegistry {
     
    mapping(bytes32 => bool) public bidIds;

     
     
    function submitBid(bytes32 bidId) external {
         
        bidIds[bidId] = true;
    }

     
     
     
    function isBidSubmitted(bytes32 bidId) external view returns (bool) {
        return bidIds[bidId];
    }
}