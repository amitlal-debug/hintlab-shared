contract Escrow {

     
    mapping (address => uint) public userBalances;

     
    address public contractOwner;

     
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this");
        _;
    }

     
    function claimFunds() external onlyOwner {
        uint currentBalance = userBalances[msg.sender];
        (bool success, ) = msg.sender.call{value: currentBalance}("");
        require(success, "Transfer failed");
        userBalances[msg.sender] = 0;
    }
}