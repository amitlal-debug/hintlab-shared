contract FunFairSale {

     
    address public contractOwner;

     
    modifier onlyOwner() {
        require(msg.sender == contractOwner);
        _;
    }

     
    function withdrawFunds() external onlyOwner {
        if (!contractOwner.call.value(address(this).balance)()) revert();
    }
}