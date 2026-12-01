contract Upgradeable {
     
    address contractOwner = 0x29999;

     
    function replace(address newImplementation) external {
         
        require(contractOwner == msg.sender, "Unauthorized");

         
        require(newImplementation.delegatecall(bytes4(keccak256("initialize()"))), "Delegatecall failed");
    }
}