contract SimpleEthBank {
    mapping (address => uint) private balances;
    mapping (address => bool) private isAccountActive;

    function withdraw(uint withdrawalAmount) public {
        require(balances[msg.sender] >= withdrawalAmount, "Insufficient balance");
        balances[msg.sender] -= withdrawalAmount;
        (bool success, ) = msg.sender.call{value: withdrawalAmount}("");
        require(success, "Transfer failed");
    }
}